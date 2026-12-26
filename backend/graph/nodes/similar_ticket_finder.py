from agents.llm import llm


def similar_ticket_finder(state):

    print(
        "✅ Similar Ticket Finder"
    )

    prompt = f"""
You are a Senior Engineering Lead.

Current Ticket:

{state.get(
    "ticket",
    ""
)}

Summary:

{state.get(
    "jira_summary",
    ""
)}

Description:

{state.get(
    "jira_description",
    ""
)}

Jira Comment Analysis:

{state.get(
    "jira_comment_analysis",
    ""
)}

Dependency Analysis:

{state.get(
    "dependency_analysis",
    ""
)}

Impact Analysis:

{state.get(
    "impact_analysis",
    ""
)}

Determine:

1. What type of ticket this is.
2. Which historical tickets would likely be similar.
3. Similar functional areas.
4. Similar components.
5. Similar permissions.
6. Similar investigation approach.

Output:

# Ticket Category

# Similar Functional Areas

# Similar Components

# Similar Permissions

# Investigation Starting Points

# Confidence Score
"""

    response = llm.invoke(prompt)

    return {
        "similar_tickets":
            response.content
    }