"""Map login username to workbench assignee keys."""

from __future__ import annotations

# username -> assignee keys shown in「我的待办」
USER_ASSIGNEE_MAP: dict[str, list[str]] = {
    "gaoju": ["gaoju"],
    "jinjing": ["jinjing"],
    "shiyu": ["shiyu"],
    "shiye": ["shiyu"],
    "admin": ["agent_lead"],
    "ckp": ["jinjing"],
    "business": ["business"],
    "owner_it": ["owner_it"],
    "owner_hr": ["owner_hr"],
    "owner_finance": ["owner_finance"],
    "owner_compliance": ["owner_compliance"],
    "owner_biso": ["owner_biso"],
    "owner_procurement": ["owner_procurement"],
}


def assignee_keys_for_user(username: str) -> list[str]:
    return USER_ASSIGNEE_MAP.get(username, [username])
