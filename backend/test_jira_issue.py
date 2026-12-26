from tools.jira_tool import (
    get_ticket_details
)

result = get_ticket_details(
    "MFS-10201"
)

print(result)