from agents.llm import llm


def git_diff_analyzer(state):

    print("✅ Git Diff Analyzer Node")

    prompt = f"""
You are a Senior Angular Architect,
Tech Lead,
and Code Reviewer.

==================================================
CURRENT BRANCH
==================================================

{state.get("git_branch", "")}

==================================================
MODIFIED FILES
==================================================

{state.get("modified_files", [])}

==================================================
CHANGED FILES
==================================================

{state.get("changed_files", [])}

==================================================
IMPACTED FILES
==================================================

{state.get("impacted_files", [])}

==================================================
DEPENDENCY ANALYSIS
==================================================

{state.get("dependency_analysis", "")}

==================================================
IMPACT ANALYSIS
==================================================

{state.get("impact_analysis", "")}

==================================================
DISCOVERED PERMISSIONS
==================================================

{state.get("discovered_permissions", [])}

==================================================
DISCOVERED ROLES
==================================================

{state.get("discovered_roles", [])}

==================================================
RULES
==================================================

Focus on:

- What the current branch actually changes
- Potential regressions
- Related screens
- Related permissions
- Related roles
- Areas requiring testing

Do NOT generate:

- implementation plans
- code changes
- patches

Use only available evidence.

==================================================
OUTPUT FORMAT
==================================================

# Branch Summary

Explain what the branch appears to modify.

# Changed Areas

Bullet list.

# Potentially Impacted Screens

Bullet list.

# Potentially Impacted Services

Bullet list.

# Permissions To Verify

Bullet list.

# Roles To Verify

Bullet list.

# Recommended Testing Areas

Bullet list.

# Risk Assessment

Low
Medium
High

# Confidence Score

0-100
"""

    response = llm.invoke(prompt)

    return {
        "git_diff_analysis":
            response.content
    }