import csv
import io
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.models import BadcaseCase
from app.db.session import get_db
from app.schemas.dashboard import DashboardAnalytics, DashboardStats
from app.services.dashboard_analytics import DIMENSIONS, get_all_dimensions, get_analytics

router = APIRouter()


@router.get("/stats", response_model=DashboardStats)
async def dashboard_stats(db: Session = Depends(get_db)):
    analytics = get_analytics(db, "status")
    s = analytics.summary
    return DashboardStats(
        pending_triage=s.open,
        open_work_orders=s.open,
        overdue_work_orders=0,
        this_week_diss_count=s.diss_count,
        label_distribution={sl.key: sl.count for sl in get_analytics(db, "root_cause").slices},
    )


@router.get("/analytics", response_model=DashboardAnalytics)
def dashboard_analytics(
    dimension: str = Query("status"),
    db: Session = Depends(get_db),
):
    return get_analytics(db, dimension)


@router.get("/export")
def export_dashboard(
    format: Literal["csv", "json"] = Query("csv"),
    db: Session = Depends(get_db),
):
    all_dims = get_all_dimensions(db)
    summary = get_analytics(db, "status").summary

    if format == "json":
        import json

        payload = {
            "summary": summary.model_dump(),
            "dimensions": {k: [s.model_dump() for s in v] for k, v in all_dims.items()},
        }
        content = json.dumps(payload, ensure_ascii=False, indent=2)
        return StreamingResponse(
            iter([content]),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=badcase-dashboard.json"},
        )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["迭代看板导出"])
    writer.writerow(["总量", summary.total, "在途", summary.open, "已关闭", summary.closed])
    writer.writerow([])

    for dim_key, slices in all_dims.items():
        dim_label = DIMENSIONS.get(dim_key, {}).get("label", dim_key)
        writer.writerow([f"维度: {dim_label}"])
        writer.writerow(["分类", "数量", "占比%"])
        for sl in slices:
            writer.writerow([sl.label, sl.count, sl.percentage])
        writer.writerow([])

    cases = db.query(BadcaseCase).order_by(BadcaseCase.id).all()
    writer.writerow(["明细列表"])
    writer.writerow(
        [
            "ID",
            "来源",
            "状态",
            "负责人",
            "根因",
            "Domain",
            "初步分析",
            "修复结果",
            "对话内容",
        ]
    )
    for c in cases:
        writer.writerow(
            [
                c.id,
                c.source_type,
                c.status,
                c.assignee,
                c.root_cause or "",
                c.domain or "",
                (c.analysis_result or "")[:80],
                (c.fix_result or "")[:80],
                (c.ask_content or "")[:120],
            ]
        )

    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=badcase-dashboard.csv"},
    )
