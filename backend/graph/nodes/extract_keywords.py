from agents.llm import llm


def extract_keywords(state):

    print("✅ Extract Keywords Node")

    requirement = f"""
    {state['jira_summary']}

    {state['jira_description']}
    """

    prompt = f"""
Extract keywords that should be used to find
actual implementation files.

Rules:

- Return JSON array only
- Maximum 5 keywords
- Use lowercase
- Single-word keywords only
- No spaces
- No explanations
- No markdown

Never return generic UI words:

view
screen
page
button
table
details
component
dialog
filter
list
form
tab

Never return generic development words:

service
services
issue
ticket
implement
implementation
feature
change
update

Prefer:

- business entities
- screen names
- permission names
- role names
- RBAC terms
- domain terminology
- API field names
- enum values
- constants already likely to exist in source code

If a role is mentioned, return the actual role.

If a permission is mentioned, return the actual permission.

Requirement:

{requirement}

Return JSON only.

Example:

[
  "readonly",
  "preference",
  "fullaccess"
]
"""

    response = llm.invoke(prompt)

    return {
        "keywords": response.content
    }