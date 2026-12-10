from foundermind.agent import build_demo_analysis

def test_demo_groups_feedback_and_preserves_evidence():
    comments = [
        "The app is slow on mobile.",
        "I cannot invite my team.",
        "Pricing is confusing."
    ]
    result = build_demo_analysis(comments)
    assert result["issues"]
    evidence = [e for issue in result["issues"] for e in issue["evidence"]]
    assert all(e in comments for e in evidence)
