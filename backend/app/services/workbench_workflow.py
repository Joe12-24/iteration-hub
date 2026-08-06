"""Badcase workflow state machine."""

from __future__ import annotations

STATUS_LABELS: dict[str, str] = {
    "pending_llm": "待大模型分派",
    "pending_gaoju": "待gaoju研判",
    "pending_jinjing": "待jinjing意图",
    "pending_owner": "待Owner补FAQ",
    "agent_lead": "Agent负责人处理",
    "pending_shiyu": "待shiyu入库",
    "pending_batch": "待跑批",
    "pending_acceptance": "待业务验收",
    "closed": "已关闭",
}

ASSIGNEE_LABELS: dict[str, str] = {
    "gaoju": "gaoju",
    "jinjing": "jinjing",
    "agent_lead": "Agent负责人",
    "shiyu": "shiyu",
    "business": "业务方",
    "owner_it": "IT Owner",
    "owner_hr": "HR Owner",
    "owner_finance": "Finance Owner",
    "owner_compliance": "Compliance Owner",
    "owner_biso": "BISO Owner",
    "owner_procurement": "Procurement Owner",
}

ROOT_CAUSE_LABELS: dict[str, str] = {
    "intent": "意图识别",
    "recall": "召回",
    "summary": "总结/改写",
    "kb_missing": "缺知识",
    "other": "其他",
}

DOMAIN_TO_OWNER: dict[str, str] = {
    "IT": "owner_it",
    "HR": "owner_hr",
    "Finance": "owner_finance",
    "Compliance": "owner_compliance",
    "BISO": "owner_biso",
    "Procurement": "owner_procurement",
}

ALLOWED_TRANSITIONS: dict[str, list[str]] = {
    "pending_llm": ["pending_gaoju", "pending_jinjing", "pending_owner"],
    "pending_gaoju": ["pending_jinjing", "pending_owner", "agent_lead"],
    "pending_jinjing": ["pending_owner", "agent_lead"],
    "pending_owner": ["pending_owner", "pending_shiyu"],
    "agent_lead": ["pending_owner", "pending_batch"],
    "pending_shiyu": ["pending_batch"],
    "pending_batch": ["pending_acceptance", "pending_gaoju"],
    "pending_acceptance": ["closed", "pending_gaoju"],
    "closed": [],
}

ACTION_PRESETS: dict[str, dict[str, str]] = {
    "to_gaoju": {"to_status": "pending_gaoju", "to_assignee": "gaoju"},
    "to_jinjing": {"to_status": "pending_jinjing", "to_assignee": "jinjing"},
    "to_owner": {"to_status": "pending_owner", "to_assignee": "owner_biso"},
    "to_shiyu": {"to_status": "pending_shiyu", "to_assignee": "shiyu"},
    "to_agent_lead": {"to_status": "agent_lead", "to_assignee": "agent_lead"},
    "to_batch": {"to_status": "pending_batch", "to_assignee": "gaoju"},
    "to_acceptance": {"to_status": "pending_acceptance", "to_assignee": "business"},
    "close": {"to_status": "closed", "to_assignee": "business"},
    "batch_fail": {"to_status": "pending_gaoju", "to_assignee": "gaoju"},
}


def owner_for_domain(domain: str | None) -> str:
    if not domain:
        return "owner_biso"
    normalized = domain.strip()
    for key, owner in DOMAIN_TO_OWNER.items():
        if key.lower() == normalized.lower():
            return owner
    return DOMAIN_TO_OWNER.get(normalized, "owner_biso")


def validate_transition(from_status: str, to_status: str) -> None:
    allowed = ALLOWED_TRANSITIONS.get(from_status, [])
    if to_status not in allowed:
        raise ValueError(f"不允许从「{STATUS_LABELS.get(from_status, from_status)}」流转到「{STATUS_LABELS.get(to_status, to_status)}」")


def initial_routing(source_type: str, rewrite_matches_original: bool, domain: str | None) -> tuple[str, str, str | None]:
    if source_type == "subscribe" and rewrite_matches_original:
        return "pending_jinjing", "jinjing", "intent"
    if source_type == "diss":
        return "pending_gaoju", "gaoju", None
    return "pending_llm", "agent_lead", None


def available_actions(status: str) -> list[str]:
    mapping = {
        "pending_llm": ["to_gaoju", "to_jinjing", "to_owner"],
        "pending_gaoju": ["to_jinjing", "to_owner", "to_agent_lead"],
        "pending_jinjing": ["to_owner", "to_agent_lead"],
        "pending_owner": ["to_owner", "to_shiyu"],
        "agent_lead": ["to_owner", "to_batch"],
        "pending_shiyu": ["to_batch"],
        "pending_batch": ["to_acceptance", "batch_fail"],
        "pending_acceptance": ["close", "batch_fail"],
        "closed": [],
    }
    return mapping.get(status, [])
