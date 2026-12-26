from agents.llm import llm


def generate_work_item_comment(state):

    print(
        "✅ Work Item Comment Generator"
    )

    prompt = f"""
You are a Senior Software Engineer.

Create a professional Azure DevOps work item update.

==================================================
TICKET
==================================================

{state.get("ticket", "")}

==================================================
JIRA SUMMARY
==================================================

{state.get("jira_summary", "")}

==================================================
IMPLEMENTATION STATUS
==================================================

{state.get("implementation_status", "")}

==================================================
TICKET RESOLUTION
==================================================

{state.get("ticket_resolution", "")}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{state.get("jira_comment_analysis", "")}

==================================================
GAP ANALYSIS
==================================================

{state.get("gap_analysis", "")}

==================================================
EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
RULES
==================================================

Use factual statements only.

Use source code evidence.

Do not invent functionality.

Do not invent implementation work.

Do not generate implementation plans.

Do not generate markdown tables.

Use professional Azure DevOps comment style.

IMPORTANT

Distinguish between:

Implementation Status

and

Current Ticket Situation.

Examples:

Implementation complete.
QA still reproduces issue.

Comment should say:

Implementation exists.
Issue still reproduced.
Further investigation required.

--------------------------------------------------

Implementation complete.
QA not tested yet.

Comment should say:

Implementation complete.
Awaiting QA validation.

==================================================
OUTPUT FORMAT
==================================================

Analysis Summary

Implemented Evidence

Current Ticket Situation

Recommended Action

Confidence Score
"""

    response = llm.invoke(prompt)

    return {
        "work_item_comment":
            response.content
    }