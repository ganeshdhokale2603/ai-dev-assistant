from agents.llm import llm


def analyze_ticket(state):

    print("✅ Analyze Ticket Node")

    ticket = f"""
Summary:

{state.get("jira_summary", "")}

Description:

{state.get("jira_description", "")}
"""

    comment_analysis = state.get(
        "jira_comment_analysis",
        ""
    )

    prompt = f"""
You are a Senior Software Engineer,
Business Analyst,
and Technical Reviewer.

Analyze this Jira ticket.

==================================================
PRIMARY INPUTS
==================================================

Ticket:

{ticket}

Jira Comment Analysis:

{comment_analysis}

Root Cause Analysis:

{state.get(
    "root_cause_analysis",
    ""
)}

Similar Ticket Analysis:

{state.get(
    "similar_tickets",
    ""
)}

==================================================
IMPORTANT RULES
==================================================

Comments may contain newer information
than the Jira description.

Prioritize:

1. Confirmed backend updates
2. Confirmed deployments
3. QA feedback
4. Retest results
5. Outstanding actions

Use comments to determine:

- Current ticket status
- Latest understanding
- Remaining work

Do not infer missing functionality
based solely on comments.

A reproduced issue does not necessarily mean
functionality is missing.

==================================================
OUTPUT FORMAT
==================================================

# Summary

Provide a concise technical summary.

# Requirements

List actual software requirements.

# Backend Feedback

Summarize confirmed backend information.

# QA Feedback

Summarize QA findings.

# Outstanding Actions

List remaining actions.

# Current Ticket Status

Choose one:

- Open
- In Progress
- Awaiting QA
- Fixed
- Reproduced
- Blocked
- Unclear
"""

    response = llm.invoke(prompt)

    return {
        "summary":
            response.content
    }