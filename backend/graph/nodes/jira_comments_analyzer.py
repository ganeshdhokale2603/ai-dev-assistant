from agents.llm import llm


def jira_comments_analyzer(state):

    print("✅ Jira Comments Analyzer Node")

    comments = state.get(
        "jira_comments",
        []
    )

    jira_summary = state.get(
        "jira_summary",
        ""
    )

    jira_description = state.get(
        "jira_description",
        ""
    )

    prompt = f"""
You are a Senior Engineering Lead,
QA Lead,
Backend Lead,
and Technical Reviewer.

==================================================
JIRA SUMMARY
==================================================

{jira_summary}

==================================================
JIRA DESCRIPTION
==================================================

{jira_description}

==================================================
JIRA COMMENTS
==================================================

{comments}

==================================================
PURPOSE
==================================================

Analyze Jira comments and determine the latest
understanding of the ticket.

Comments are usually more recent than
the original Jira description.

==================================================
COMMENT CLASSIFICATION
==================================================

Identify:

1. Developer feedback
2. QA feedback
3. Backend confirmations
4. Deployment updates
5. Retest requests
6. Outstanding blockers
7. Outstanding actions

==================================================
CRITICAL ANALYSIS RULES
==================================================

Comments often contain more recent information
than the original Jira description.

Use comments to determine:

- Backend confirmations
- QA feedback
- Deployment status
- Retest requests
- Outstanding actions

Backend Confirmation Examples:

- mapped
- fixed
- implemented
- deployed
- completed
- merged

QA Feedback Examples:

- retested
- reproduced
- still occurring
- passed
- failed

Deployment Examples:

- deployed
- promoted
- released
- in SIT
- in UAT

IMPORTANT

Comments should influence:

- QA Feedback
- Backend Feedback
- Current Ticket Status
- Outstanding Actions

Comments must NOT be treated as proof
that software functionality is missing.

==================================================
CURRENT TICKET STATUS
==================================================

Choose one:

Open
In Progress
Awaiting QA
Fixed
Reproduced
Blocked
Unclear

==================================================
OUTPUT FORMAT
==================================================

# Comment Summary

# Developer Feedback

# QA Feedback

# Backend Feedback

# Deployment Status

# Outstanding Actions

# Current Ticket Status

# Confidence Score

0-100
"""

    response = llm.invoke(prompt)

    return {
        "jira_comment_analysis":
            response.content
    }