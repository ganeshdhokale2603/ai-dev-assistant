from agents.llm import llm


def regression_analyzer(state):

    print("✅ Regression Analyzer Node")

    prompt = f"""
You are a Senior QA Lead,
Angular Architect,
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
IMPACTED FILES
==================================================

{state.get("impacted_files", [])}

==================================================
CHANGED FILES
==================================================

{state.get("changed_files", [])}

==================================================
MODIFIED FILES
==================================================

{state.get("modified_files", [])}

==================================================
DISCOVERED PERMISSIONS
==================================================

{state.get("discovered_permissions", [])}

==================================================
DISCOVERED ROLES
==================================================

{state.get("discovered_roles", [])}

==================================================
EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
RULES
==================================================

Use evidence only.

Focus on:

- Regression risk
- Screens affected
- Components affected
- Permissions affected
- Roles affected

Do not generate implementation tasks.

Do not generate code changes.

Determine:

1. High Risk Areas
2. Medium Risk Areas
3. Low Risk Areas
4. Screens To Retest
5. Components To Retest
6. Permissions To Validate
7. Roles To Validate
8. Recommended Regression Scope

==================================================
OUTPUT FORMAT
==================================================

# Regression Summary

Short summary.

# High Risk Areas

Bullet list.

# Medium Risk Areas

Bullet list.

# Low Risk Areas

Bullet list.

# Screens To Retest

Bullet list.

# Components To Retest

Bullet list.

# Permissions To Validate

Bullet list.

# Roles To Validate

Bullet list.

# Recommended Regression Testing

Bullet list.

# Risk Score

Choose one:

Low
Medium
High

# Confidence Score

0-100
"""

    response = llm.invoke(prompt)

    return {
        "regression_summary":
            response.content
    }