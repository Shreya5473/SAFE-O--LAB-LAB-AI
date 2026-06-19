from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..utils.jira import create_jira_ticket
from .waf import update_log_jira_key

router = APIRouter(prefix="/jira", tags=["Jira Integration"])


class JiraCreateRequest(BaseModel):
    request_id: str
    source_system: str
    risk_score: float


@router.post("/create")
async def create_jira_issue(req: JiraCreateRequest):
    """Create a Jira issue for a blocked/warned event and update the log record."""
    key = create_jira_ticket(req.request_id, req.source_system, req.risk_score)
    if not key:
        raise HTTPException(status_code=500, detail="Failed to create Jira ticket")

    # Update log in memory
    update_log_jira_key(req.request_id, key)

    return {"ok": True, "jira_ticket_key": key}
