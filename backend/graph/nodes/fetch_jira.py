from tools.jira_tool import (
    get_ticket_details
)


def fetch_jira(state):

    print("✅ Jira Node")

    jira_data = get_ticket_details(
        state["ticket"]
    )

    return {
        "jira_summary":
            jira_data["summary"],

        "jira_description":
            jira_data["description"],

        "jira_assignee":
            jira_data["assignee"],

        "jira_reporter":
            jira_data["reporter"],

        "jira_labels":
            jira_data["labels"],

        "jira_comments":
            jira_data.get(
                "comments",
                []
            )
    }