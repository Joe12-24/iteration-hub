from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import TriageLabel, UserRole


class FeedbackItemOut(BaseModel):
    id: str
    source_conversation_id: str
    ask_content: str
    answer_content: str | None = None
    diss_reason: str | None = None
    diss_time: datetime | None = None
    department: str | None = None
    triage_status: str = "pending"
    label: TriageLabel | None = None


class FeedbackListResponse(BaseModel):
    items: list[FeedbackItemOut]
    total: int
    page: int
    page_size: int


class FeedbackSyncResponse(BaseModel):
    synced_count: int
    batch_id: str
    message: str


class TriageCreate(BaseModel):
    feedback_item_id: str
    label: TriageLabel
    note: str | None = None
    assignee_id: str | None = None
    department: str | None = None


class TriageResponse(BaseModel):
    id: str
    feedback_item_id: str
    label: TriageLabel
    assigned_role: UserRole | None = None
    work_order_id: str | None = None
    message: str


class WorkOrderOut(BaseModel):
    id: str
    feedback_item_id: str
    type: str
    status: str
    assignee_role: UserRole
    due_at: datetime | None = None
    ask_content: str | None = None
    label: TriageLabel | None = None


class WorkOrderSubmit(BaseModel):
    submitted_content: dict = Field(default_factory=dict)


class DashboardStats(BaseModel):
    pending_triage: int = 0
    open_work_orders: int = 0
    overdue_work_orders: int = 0
    this_week_diss_count: int = 0
    label_distribution: dict[str, int] = Field(default_factory=dict)
