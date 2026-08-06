from pydantic import BaseModel, Field


class DimensionSlice(BaseModel):
    key: str
    label: str
    count: int
    percentage: float = 0


class DashboardSummary(BaseModel):
    total: int = 0
    open: int = 0
    closed: int = 0
    diss_count: int = 0
    subscribe_count: int = 0
    closed_this_week: int = 0
    closed_this_month: int = 0
    pending_batch: int = 0


class DimensionOption(BaseModel):
    key: str
    label: str
    chart_types: list[str] = Field(default_factory=lambda: ["table", "bar", "pie"])


class DashboardAnalytics(BaseModel):
    summary: DashboardSummary
    dimension: str
    dimension_label: str
    slices: list[DimensionSlice]
    available_dimensions: list[DimensionOption]


class DashboardStats(BaseModel):
    pending_triage: int = 0
    open_work_orders: int = 0
    overdue_work_orders: int = 0
    this_week_diss_count: int = 0
    label_distribution: dict[str, int] = Field(default_factory=dict)
