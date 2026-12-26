from agents.llm import llm


def codebase_qa(state):

    print("✅ Codebase QA Node")

    prompt = f"""
You are a Senior Angular Architect.

Answer questions about the codebase.

Source Code:

{state.get("code_context", [])}

Dependencies:

{state.get("dependency_analysis", "")}

Evidence:

{state.get("evidence_list", [])}

Permissions:

{state.get("discovered_permissions", [])}

Roles:

{state.get("discovered_roles", [])}

Create a knowledge summary.

Return:

# Key Components

# Key Services

# RBAC Locations

# Important Dependencies

# Common Investigation Starting Points
"""

    response = llm.invoke(prompt)

    return {
        "codebase_knowledge":
            response.content
    }
