"""Aggregate badcase statistics for dashboard."""

from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import BadcaseCase
from app.schemas.dashboard import DashboardAnalytics, DashboardSummary, DimensionOption, DimensionSlice
from app.services.workbench_workflow import ASSIGNEE_LABELS, ROOT_CAUSE_LABELS, STATUS_LABELS

SOURCE_LABELS = {"diss": "点踩", "subscribe": "显示订阅"}

DIMENSIONS: dict[str, dict] = {
    "status": {"label": "流转状态", "chart_types": ["table", "bar", "pie"]},
    "source": {"label": "来源类型", "chart_types": ["table", "bar", "pie"]},
    "root_cause": {"label": "根因类型", "chart_types": ["table", "bar", "pie"]},
    "assignee": {"label": "当前负责人", "chart_types": ["table", "bar", "pie"]},
    "domain": {"label": "Domain", "chart_types": ["table", "bar", "pie"]},
    "analysis": {"label": "初步分析结果", "chart_types": ["table", "bar", "pie"]},
    "fix_result": {"label": "修复结果", "chart_types": ["table", "bar", "pie"]},
    "week_trend": {"label": "每周更新量", "chart_types": ["table", "bar", "line"]},
    "month_trend": {"label": "每月关闭量", "chart_types": ["table", "bar", "line"]},
}


def _label_for(dimension: str, key: str | None) -> str:
    if not key or key == "unknown":
        return "未分类"
    mappers = {
        "status": STATUS_LABELS,
        "source": SOURCE_LABELS,
        "root_cause": ROOT_CAUSE_LABELS,
        "assignee": ASSIGNEE_LABELS,
    }
    if dimension in mappers:
        return mappers[dimension].get(key, key)
    return key


def _build_slices(rows: list[tuple[str | None, int]], dimension: str) -> list[DimensionSlice]:
    total = sum(count for _, count in rows) or 1
    slices: list[DimensionSlice] = []
    for key, count in sorted(rows, key=lambda x: x[1], reverse=True):
        normalized = key or "unknown"
        slices.append(
            DimensionSlice(
                key=normalized,
                label=_label_for(dimension, normalized if normalized != "unknown" else None),
                count=count,
                percentage=round(count / total * 100, 1),
            )
        )
    return slices


def _summary(db: Session) -> DashboardSummary:
    total = db.query(func.count(BadcaseCase.id)).scalar() or 0
    closed = db.query(func.count(BadcaseCase.id)).filter(BadcaseCase.status == "closed").scalar() or 0
    diss = db.query(func.count(BadcaseCase.id)).filter(BadcaseCase.source_type == "diss").scalar() or 0
    subscribe = db.query(func.count(BadcaseCase.id)).filter(BadcaseCase.source_type == "subscribe").scalar() or 0
    pending_batch = (
        db.query(func.count(BadcaseCase.id)).filter(BadcaseCase.status == "pending_batch").scalar() or 0
    )

    week_start = datetime.utcnow() - timedelta(days=7)
    month_start = datetime.utcnow() - timedelta(days=30)
    closed_week = (
        db.query(func.count(BadcaseCase.id))
        .filter(BadcaseCase.status == "closed", BadcaseCase.closed_at >= week_start)
        .scalar()
        or 0
    )
    closed_month = (
        db.query(func.count(BadcaseCase.id))
        .filter(BadcaseCase.status == "closed", BadcaseCase.closed_at >= month_start)
        .scalar()
        or 0
    )

    return DashboardSummary(
        total=total,
        open=total - closed,
        closed=closed,
        diss_count=diss,
        subscribe_count=subscribe,
        closed_this_week=closed_week,
        closed_this_month=closed_month,
        pending_batch=pending_batch,
    )


def _group_by_field(db: Session, field_name: str) -> list[tuple[str | None, int]]:
    field = getattr(BadcaseCase, field_name)
    rows = db.query(field, func.count(BadcaseCase.id)).group_by(field).all()
    return [(k, v) for k, v in rows]


def _week_trend(db: Session) -> list[tuple[str | None, int]]:
    rows = (
        db.query(
            func.strftime("%Y-W%W", BadcaseCase.updated_at),
            func.count(BadcaseCase.id),
        )
        .group_by(func.strftime("%Y-W%W", BadcaseCase.updated_at))
        .order_by(func.strftime("%Y-W%W", BadcaseCase.updated_at))
        .all()
    )
    return [(k, v) for k, v in rows]


def _month_closed_trend(db: Session) -> list[tuple[str | None, int]]:
    rows = (
        db.query(
            func.strftime("%Y-%m", BadcaseCase.closed_at),
            func.count(BadcaseCase.id),
        )
        .filter(BadcaseCase.status == "closed", BadcaseCase.closed_at.isnot(None))
        .group_by(func.strftime("%Y-%m", BadcaseCase.closed_at))
        .order_by(func.strftime("%Y-%m", BadcaseCase.closed_at))
        .all()
    )
    return [(k or "unknown", v) for k, v in rows]


def get_analytics(db: Session, dimension: str = "status") -> DashboardAnalytics:
    if dimension not in DIMENSIONS:
        dimension = "status"

    field_map = {
        "status": "status",
        "source": "source_type",
        "root_cause": "root_cause",
        "assignee": "assignee",
        "domain": "domain",
        "analysis": "analysis_result",
        "fix_result": "fix_result",
    }

    if dimension == "week_trend":
        rows = _week_trend(db)
    elif dimension == "month_trend":
        rows = _month_closed_trend(db)
    else:
        rows = _group_by_field(db, field_map[dimension])

    meta = DIMENSIONS[dimension]
    return DashboardAnalytics(
        summary=_summary(db),
        dimension=dimension,
        dimension_label=meta["label"],
        slices=_build_slices(rows, dimension),
        available_dimensions=[
            DimensionOption(key=k, label=v["label"], chart_types=v["chart_types"])
            for k, v in DIMENSIONS.items()
        ],
    )


def get_all_dimensions(db: Session) -> dict[str, list[DimensionSlice]]:
    result: dict[str, list[DimensionSlice]] = {}
    for dim in DIMENSIONS:
        result[dim] = get_analytics(db, dim).slices
    return result
