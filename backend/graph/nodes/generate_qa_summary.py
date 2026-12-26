from agents.llm import llm


def generate_qa_summary(state):

    print("✅ Generate QA Summary Node")

    prompt = f"""
You are a Senior QA Lead,
Angular Test Engineer,
and Release Manager.

==================================================
TICKET
==================================================

{state.get("ticket", "")}

==================================================
JIRA SUMMARY
==================================================

{state.get("jira_summary", "")}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{state.get("jira_comment_analysis", "")}

==================================================
IMPLEMENTATION STATUS
==================================================

{state.get("implementation_status", "")}

==================================================
TICKET RESOLUTION
==================================================

{state.get("ticket_resolution", "")}

==================================================
EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
IMPACT ANALYSIS
==================================================

{state.get("impact_analysis", "")}

==================================================
DISCOVERED PERMISSIONS
==================================================

{state.get("discovered_permissions", [])}

==================================================
RULES
==================================================

Focus on QA validation.

Do not generate implementation tasks.

Do not generate code changes.

Use evidence only.

Generate practical QA guidance.

Identify:

- Functionality verified in code
- Areas requiring testing
- Regression areas
- Permissions to validate
- Risks

==================================================
OUTPUT FORMAT
==================================================

# QA Summary

Short overall summary.

# Features Verified

List features already found in code.

# Areas To Validate

List QA scenarios requiring validation.

# Regression Areas

List impacted modules/screens.

# Permissions To Validate

List permissions discovered in code.

# Risk Assessment

Choose one:

Low
Medium
High

# Recommended QA Actions

Bullet list.

# Confidence Score

0-100
"""

    response = llm.invoke(prompt)

    return {
        "qa_summary":
            response.content
    }