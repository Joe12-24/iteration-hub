from fastapi import APIRouter, HTTPException

from app.schemas.common import LoginRequest, TokenResponse, UserRole

router = APIRouter()

# P0 stub — P2 替换为 DB + JWT
_STUB_USERS = {
    "admin": {"password": "changeme", "role": UserRole.AGENT_LEAD, "display_name": "Agent负责人"},
    "ckp": {"password": "changeme", "role": UserRole.CKP, "display_name": "CKP对接人"},
    "business": {"password": "changeme", "role": UserRole.BUSINESS, "display_name": "业务人员"},
    "shiye": {"password": "changeme", "role": UserRole.KB_ADMIN, "display_name": "Shiye"},
}


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    user = _STUB_USERS.get(body.username)
    if not user or user["password"] != body.password:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    return TokenResponse(
        access_token=f"stub-token-{body.username}",
        role=user["role"],
        display_name=user["display_name"],
    )
