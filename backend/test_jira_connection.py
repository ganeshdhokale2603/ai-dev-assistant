import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = (
    f"{os.getenv('JIRA_BASE_URL')}"
    "/rest/api/3/myself"
)

response = requests.get(
    url,
    auth=(
        os.getenv("JIRA_EMAIL"),
        os.getenv("JIRA_API_TOKEN")
    ),
    headers={
        "Accept": "application/json"
    }
)

print(response.status_code)
print(response.text)