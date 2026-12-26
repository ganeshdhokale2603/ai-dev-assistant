from agents.llm import llm


def dependency_analysis(state):

    print("✅ Dependency Analysis Node")

    prompt = f"""
You are a Senior Angular Architect.

Analyze source code dependencies.

Impacted Files:

{state.get("impacted_files", [])}

Source Code:

{state.get("code_context", [])}

Permissions:

{state.get("discovered_permissions", [])}

Roles:

{state.get("discovered_roles", [])}

Evidence:

{state.get("evidence_list", [])}

==================================================
GOAL
==================================================

Determine:

1. Component dependencies
2. Service dependencies
3. RBAC dependencies
4. UI dependencies
5. Direct dependencies
6. Indirect dependencies
7. Permissions affected
8. Roles affected

==================================================
RULES
==================================================

Use only evidence.

Do not invent:

- services
- APIs
- permissions
- components

Every dependency must reference:

- source code
- imports
- evidence

==================================================
OUTPUT FORMAT
==================================================

# Dependency Summary

# Direct Dependencies

File:
Dependency:
Reason:

# Indirect Dependencies

File:
Dependency:
Reason:

# RBAC Dependencies

# Permissions Impacted

# Roles Impacted

# Potential Impact Areas

# Confidence Score
"""

    response = llm.invoke(prompt)

    print(
        "DEPENDENCY NODE OUTPUT:",
        response.content[:200]
    )

    return {
        "dependency_analysis":
            response.content
    }