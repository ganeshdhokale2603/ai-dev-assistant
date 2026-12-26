from agents.llm import llm


def ado_comment_generator(state):

    print("✅ ADO Comment Generator Node")

    prompt = f"""
You are a Senior Software Engineer.

Create a professional Azure DevOps work item comment.

Ticket:

{state.get("ticket", "")}

Jira Summary:

{state.get("jira_summary", "")}

Implementation Status:

{state.get("implementation_status", "")}

Gap Analysis:

{state.get("gap_analysis", "")}

Review Report:

{state.get("review_report", "")}

Ticket Resolution:

{state.get("ticket_resolution", "")}

Evidence:

{state.get("readonly_evidence", [])}

Rules:

- Keep the comment concise.
- Use factual statements only.
- Use evidence from source code.
- Do not invent functionality.
- Do not recommend work already completed.
- If the ticket is already implemented, clearly state that.
- If QA validation is required, mention it.
- Do not include markdown tables.
- Do not include code blocks.

Return format:

Analysis Summary

Implemented Evidence

Conclusion

Recommended Action

Confidence Score
"""

    response = llm.invoke(prompt)

    return {
        "ado_comment": response.content
    }
