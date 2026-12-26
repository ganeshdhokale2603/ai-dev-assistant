from agents.llm import llm


def impact_analyzer(state):

    print(
        "✅ Impact Analyzer Node"
    )

    prompt = f"""
You are a Senior Angular Architect,
Tech Lead,
and QA Lead.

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
DEPENDENCY ANALYSIS
==================================================

{state.get("dependency_analysis", "")}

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
DISCOVERED ROLES
==================================================

{state.get("discovered_roles", [])}

==================================================
DISCOVERED PERMISSIONS
==================================================

{state.get("discovered_permissions", [])}

==================================================
EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
RULES
==================================================

Focus on impact.

Do not generate:

- implementation plans
- code changes
- documentation tasks

Determine:

1. Direct impact
2. Indirect impact
3. Related screens
4. Related services
5. Related permissions
6. Related roles
7. Components requiring verification
8. Regression testing impact

Use evidence only.

==================================================
OUTPUT FORMAT
==================================================

# Impact Summary

Short summary.

# Direct Impact

Bullet list.

# Indirect Impact

Bullet list.

# Related Screens

Bullet list.

# Related Components

Bullet list.

# Related Services

Bullet list.

# Permissions Impacted

Bullet list.

# Roles Impacted

Bullet list.

# Areas Requiring Verification

Bullet list.

# Regression Testing Impact

Bullet list.

# Risk Score

Low
Medium
High

# Confidence Score

0-100
"""

    response = llm.invoke(prompt)

    print(
        "IMPACT NODE OUTPUT:",
        response.content[:200]
    )

    return {
        "impact_analysis":
            response.content
    }