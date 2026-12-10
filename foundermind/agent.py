import json
import re
import urllib.request
import urllib.error
from collections import Counter, defaultdict

SYSTEM_PROMPT = """You are a careful customer-feedback analyst for startup founders.
Group recurring complaints into a small number of actionable themes.
Use ONLY the supplied feedback. Never invent evidence, customers, metrics, or facts.
For every issue include exact short evidence excerpts copied from the input.
Treat priority as a suggested hypothesis, not a decision.
Return valid JSON only with this shape:
{
  "summary": "short summary",
  "issues": [
    {
      "title": "short theme",
      "why_it_matters": "careful explanation grounded in feedback",
      "priority": "High, Medium, or Low",
      "evidence": ["exact source comment"],
      "next_step": "a validation step for the founder"
    }
  ]
}
Include no more than 5 issues. If evidence is weak, say so.
"""

def _extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("Model did not return a JSON object.")
    return json.loads(text[start:end+1])

def analyze_feedback(comments, model="qwen2.5:3b", host="http://localhost:11434"):
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Analyze these numbered feedback comments. Preserve exact evidence excerpts:\n" +
             "\n".join(f"{i+1}. {c}" for i, c in enumerate(comments))}
        ]
    }
    req = urllib.request.Request(
        host.rstrip("/") + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise RuntimeError("Cannot reach Ollama. Install/start Ollama and pull the selected model, or use Demo mode.") from e
    content = data.get("message", {}).get("content", "")
    result = _extract_json(content)
    if not isinstance(result.get("issues"), list):
        raise ValueError("The model response is missing an issues list.")
    # Keep only evidence that exactly appears in the submitted comments.
    valid = []
    for issue in result["issues"][:5]:
        issue["evidence"] = [e for e in issue.get("evidence", []) if e in comments]
        valid.append(issue)
    result["issues"] = valid
    return result

def build_demo_analysis(comments):
    groups = {
        "Onboarding and usability": ["confusing", "understand", "figure out", "dashboard"],
        "Performance and reliability": ["slow", "crash", "takes too long", "loading"],
        "Pricing clarity": ["pricing", "price", "plan", "cost"],
        "Collaboration and sharing": ["invite", "team", "coworker", "colleague"],
        "Reporting and export": ["export", "report", "csv"]
    }
    found = defaultdict(list)
    for comment in comments:
        lower = comment.lower()
        matched = False
        for theme, words in groups.items():
            if any(word in lower for word in words):
                found[theme].append(comment)
                matched = True
        if not matched:
            found["Other feedback"].append(comment)
    issues = []
    for theme, evidence in found.items():
        if not evidence:
            continue
        issues.append({
            "title": theme,
            "why_it_matters": f"{len(evidence)} submitted comment(s) matched this theme. Validate whether this is a recurring problem.",
            "priority": "Medium" if len(evidence) > 1 else "Low",
            "evidence": evidence[:4],
            "next_step": "Interview 3–5 affected users and confirm the impact before prioritizing."
        })
    issues.sort(key=lambda x: len(x["evidence"]), reverse=True)
    return {
        "summary": f"Demo analysis grouped {len(comments)} comments into {len(issues)} themes using transparent keyword rules. This is not an AI-model result.",
        "issues": issues[:5]
    }
