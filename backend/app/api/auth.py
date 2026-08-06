from fastapi import APIRouter, HTTPException

from app.schemas.common import LoginRequest, TokenResponse, UserRole
from app.services.user_assignee import assignee_keys_for_user

router = APIRouter()

_STUB_USERS = {
    "admin": {"password": "changeme", "role": UserRole.AGENT_LEAD, "display_name": "Agent负责人"},
    "gaoju": {"password": "changeme", "role": UserRole.AGENT_LEAD, "display_name": "高举"},
    "jinjing": {"password": "changeme", "role": UserRole.CKP, "display_name": "jinjing"},
    "ckp": {"password": "changeme", "role": UserRole.CKP, "display_name": "CKP对接人"},
    "shiyu": {"password": "changeme", "role": UserRole.KB_ADMIN, "display_name": "shiyu"},
    "shiye": {"password": "changeme", "role": UserRole.KB_ADMIN, "display_name": "Shiye"},
    "business": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "业务人员"},
    "owner_it": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "IT Owner"},
    "owner_hr": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "HR Owner"},
    "owner_finance": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "Finance Owner"},
    "owner_compliance": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "Compliance Owner"},
    "owner_biso": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "BISO Owner"},
    "owner_procurement": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "Procurement Owner"},
}


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    user = _STUB_USERS.get(body.username)
    if not user or user["password"] != body.password:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    assignees = assignee_keys_for_user(body.username)
    return TokenResponse(
        access_token=f"stub-token-{body.username}",
        role=user["role"],
        display_name=user["display_name"],
        username=body.username,
        assignees=assignees,
    )
