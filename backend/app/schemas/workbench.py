from datetime import datetime

from pydantic import BaseModel, Field


class TransitionOut(BaseModel):
    id: int
    action: str
    from_status: str
    to_status: str
    from_assignee: str | None
    to_assignee: str | None
    operator: str
    note: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class CaseOut(BaseModel):
    id: int
    external_key: str
    source_type: str
    status: str
    assignee: str
    root_cause: str | None
    domain: str | None
    domain_field: str | None
    ask_content: str | None
    answer_content: str | None
    diss_reason: str | None
    analysis_result: str | None
    owner_note: str | None
    fix_result: str | None
    faq_draft: str | None
    workflow_note: str | None
    request_id: str | None
    conversation_id: str | None
    chat_link: str | None
    raw_json: str | None
    batch_passed: bool | None
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None

    model_config = {"from_attributes": True}


class CaseDetailOut(CaseOut):
    transitions: list[TransitionOut] = Field(default_factory=list)
    available_actions: list[str] = Field(default_factory=list)


class CaseListResponse(BaseModel):
    items: list[CaseOut]
    total: int
    page: int
    page_size: int


class CaseUpdate(BaseModel):
    domain: str | None = None
    root_cause: str | None = None
    ask_content: str | None = None
    answer_content: str | None = None
    diss_reason: str | None = None
    analysis_result: str | None = None
    owner_note: str | None = None
    fix_result: str | None = None
    faq_draft: str | None = None
    workflow_note: str | None = None


class CaseTransitionRequest(BaseModel):
    action: str
    operator: str = "admin"
    note: str | None = None
    to_status: str | None = None
    to_assignee: str | None = None
    domain: str | None = None
    root_cause: str | None = None
    batch_passed: bool | None = None


class ImportResponse(BaseModel):
    imported: int
    skipped: int
    source: str
    columns: int | None = None


class WorkbenchMetaOut(BaseModel):
    statuses: dict[str, str]
    assignees: dict[str, str]
    root_causes: dict[str, str]
    domains: list[str]


class WorkbenchStatsOut(BaseModel):
    total: int
    open: int
    closed: int
    by_status: dict[str, int]
    by_source: dict[str, int]
    by_assignee: dict[str, int]
    by_root_cause: dict[str, int]
