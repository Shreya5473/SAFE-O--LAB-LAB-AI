import os
import logging
from pathlib import Path
import requests
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env in either workspace root or backend root
load_dotenv(Path(__file__).resolve().parents[3] / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("safeo.jira")

API_URL = os.getenv("JIRA_BASE_URL", "https://dubai-team-bre8d40e.atlassian.net").rstrip("/") + "/rest/api/3/issue"
USERNAME = os.getenv("JIRA_USER_EMAIL", "f20240292@dubai.bits-pilani.ac.in")
API_TOKEN = os.getenv("JIRA_API_TOKEN", "")


def create_jira_ticket(request_id: str, source: str, risk_score: float) -> Optional[str]:
    """Create a Jira ticket for a blocked request in Atlassian Document Format (ADF)."""
    if not API_TOKEN:
        logger.error("Jira API token not set in environment (JIRA_API_TOKEN)")
        return None

    payload = {
        "fields": {
            "project": {"key": "KAN"},
            "summary": f"Risk Alert: Request {request_id} Blocked",
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Source: {source}\nRisk Score: {risk_score}"
                            }
                        ]
                    }
                ]
            },
            "issuetype": {"name": "Task"}
        }
    }
    try:
        resp = requests.post(
            API_URL,
            json=payload,
            auth=(USERNAME, API_TOKEN),
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        if resp.status_code == 201:
            data = resp.json()
            key = data.get("key")
            logger.info(f"Jira ticket created successfully: {key}")
            return key
        else:
            logger.error(f"Jira ticket creation failed: {resp.status_code} - {resp.text}")
    except Exception as e:
        logger.error(f"Error creating Jira ticket: {e}")
    return None
