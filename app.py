import streamlit as st
import pandas as pd
from foundermind.agent import analyze_feedback, build_demo_analysis

st.set_page_config(page_title="FOUNDERMIND AI", page_icon="🧠", layout="wide")
st.title("🧠 FOUNDERMIND AI")
st.caption("Customer-feedback intelligence for early-stage founders")
st.info("The agent organizes feedback and proposes priorities. You remain responsible for approving every conclusion.")

with st.sidebar:
    st.header("Workspace")
    mode = st.selectbox("Analysis mode", ["Demo mode (no API needed)", "Local AI with Ollama"])
    model = st.text_input("Ollama model", value="qwen2.5:3b", disabled=(mode.startswith("Demo")))
    st.caption("Local AI runs on your computer. No paid API is required.")

st.subheader("1. Add customer feedback")
sample = """I love the product, but onboarding is confusing.
The app takes too long to load on my phone.
I could not understand how to invite my team.
Pricing is unclear. I don't know which plan I need.
The mobile app crashes when I upload a profile photo.
I need a way to export my reports to CSV.
It took me 20 minutes to figure out the dashboard.
The app is slow when I open large reports.
I want to invite coworkers without contacting support.
I am not sure what features are included in each plan."""
feedback_text = st.text_area("Paste feedback (one comment per line)", value=sample, height=220)
uploaded = st.file_uploader("Or upload a CSV with a 'feedback' column", type=["csv"])
if uploaded:
    try:
        df = pd.read_csv(uploaded)
        if "feedback" not in df.columns:
            st.error("CSV must contain a column named 'feedback'.")
        else:
            feedback_text = "\n".join(df["feedback"].dropna().astype(str).tolist())
            st.success(f"Loaded {len(df)} feedback rows.")
    except Exception as e:
        st.error(f"Could not read CSV: {e}")

if st.button("Analyze feedback", type="primary", use_container_width=True):
    comments = [x.strip() for x in feedback_text.splitlines() if x.strip()]
    if not comments:
        st.warning("Add at least one feedback comment.")
    else:
        with st.spinner("The agent is analyzing feedback..."):
            try:
                if mode.startswith("Demo"):
                    result = build_demo_analysis(comments)
                else:
                    result = analyze_feedback(comments, model=model)
                st.session_state["analysis"] = result
                st.session_state["approved"] = set()
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

if "analysis" in st.session_state:
    result = st.session_state["analysis"]
    st.divider()
    st.subheader("2. Agent findings")
    st.write(result.get("summary", ""))
    st.caption("Treat these as hypotheses until you validate them with customers.")
    issues = result.get("issues", [])
    if not issues:
        st.warning("No issues were returned. Try adding more specific feedback.")
    for i, issue in enumerate(issues):
        with st.container(border=True):
            st.markdown(f"### {i+1}. {issue.get('title', 'Untitled issue')}")
            st.write(issue.get("why_it_matters", ""))
            st.write(f"**Suggested priority:** {issue.get('priority', 'Not rated')}")
            st.write("**Evidence from submitted feedback:**")
            for excerpt in issue.get("evidence", []):
                st.markdown(f"- “{excerpt}”")
            st.write(f"**Suggested next step:** {issue.get('next_step', 'Validate with customers')}")
            approved = st.checkbox(
                "I reviewed this finding and approve it for my shortlist",
                key=f"approve_{i}",
                value=i in st.session_state["approved"]
            )
            if approved:
                st.session_state["approved"].add(i)
            else:
                st.session_state["approved"].discard(i)

    st.divider()
    st.subheader("3. Founder decision")
    st.write(f"Approved findings: **{len(st.session_state['approved'])} / {len(issues)}**")
    if st.button("Export approved shortlist", type="primary"):
        approved_rows = [issues[i] for i in sorted(st.session_state["approved"]) if i < len(issues)]
        if not approved_rows:
            st.warning("Approve at least one finding before exporting.")
        else:
            out = pd.DataFrame(approved_rows)
            st.download_button(
                "Download approved shortlist (CSV)",
                out.to_csv(index=False).encode("utf-8"),
                file_name="foundermind_approved_shortlist.csv",
                mime="text/csv"
            )

    with st.expander("Responsible AI and limitations"):
        st.markdown("""
        - The model can misunderstand sarcasm, context, or uncommon wording.
        - Frequency does not automatically mean business importance.
        - Submitted feedback may contain personal information; remove it before analysis.
        - Evidence excerpts are shown so the founder can challenge each finding.
        - The agent does not contact customers, change a product, or make business decisions.
        - Demo mode uses transparent keyword grouping, not an LLM.
        """)
