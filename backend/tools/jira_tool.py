import os
import requests

from dotenv import load_dotenv

load_dotenv()

JIRA_BASE_URL = os.getenv(
    "JIRA_BASE_URL"
)

JIRA_EMAIL = os.getenv(
    "JIRA_EMAIL"
)

JIRA_API_TOKEN = os.getenv(
    "JIRA_API_TOKEN"
)

def extract_text(node):

    if isinstance(node, dict):

        text = ""

        if node.get("type") == "text":
            text += node.get(
                "text",
                ""
            )

        for child in node.get(
            "content",
            []
        ):
            text += extract_text(
                child
            )

        return text

    if isinstance(node, list):

        return "".join(
            extract_text(item)
            for item in node
        )

    return ""


def get_ticket_details(
    ticket_id: str
):

    url = (
        f"{JIRA_BASE_URL}"
        f"/rest/api/3/issue/{ticket_id}"
    )

    response = requests.get(
        url,
        auth=(
            JIRA_EMAIL,
            JIRA_API_TOKEN
        ),
        headers={
            "Accept": "application/json"
        }
    )

    response.raise_for_status()

    issue = response.json()

    fields = issue.get(
        "fields",
        {}
    )

    summary = fields.get(
        "summary",
        ""
    )

    description = extract_text(
        fields.get(
            "description",
            {}
        )
    )

    assignee = fields.get(
        "assignee",
        {}
    )

    reporter = fields.get(
        "reporter",
        {}
    )

    labels = fields.get(
        "labels",
        []
    )

    comments = []

    for item in (
        fields.get(
            "comment",
            {}
        ).get(
            "comments",
            []
        )
    ):

        comments.append(
            {
                "author": item.get(
                    "author",
                    {}
                ).get(
                    "displayName",
                    ""
                ),

                "body": extract_text(
                    item.get(
                        "body",
                        {}
                    )
                )
            }
        )

    return {
        "ticket": ticket_id,
        "summary": summary,
        "description": description,
        "assignee": assignee,
        "reporter": reporter,
        "labels": labels,
        "comments": comments
    }

    