from enum import Enum

from pydantic import BaseModel


class UserRole(str, Enum):
    AGENT_LEAD = "agent_lead"
    CKP = "ckp"
    BUSINESS = "business"
    KB_ADMIN = "kb_admin"


class TriageLabel(str, Enum):
    INTENT_ROUTING_ERROR = "intent_routing_error"
    KB_MISSING = "kb_missing"
    KB_OUTDATED = "kb_outdated"
    PROMPT_ISSUE = "prompt_issue"
    PENDING_BUSINESS = "pending_business"


LABEL_TO_ROLE: dict[TriageLabel, UserRole | None] = {
    TriageLabel.INTENT_ROUTING_ERROR: UserRole.CKP,
    TriageLabel.KB_MISSING: UserRole.BUSINESS,
    TriageLabel.KB_OUTDATED: None,
    TriageLabel.PROMPT_ISSUE: None,
    TriageLabel.PENDING_BUSINESS: UserRole.BUSINESS,
}


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: UserRole
    display_name: str
    username: str
    assignees: list[str] = []
