from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_username
from app.db.models import BadcaseCase, CaseTransition
from app.db.session import get_db
from app.schemas.workbench import (
    CaseDetailOut,
    CaseListResponse,
    CaseOut,
    CaseTransitionRequest,
    CaseUpdate,
    ImportResponse,
    TransitionOut,
    WorkbenchMetaOut,
    WorkbenchStatsOut,
)
from app.services.workbench_import import import_from_local_file
from app.services.user_assignee import assignee_keys_for_user
from app.services.workbench_workflow import (
    ACTION_PRESETS,
    ASSIGNEE_LABELS,
    DOMAIN_TO_OWNER,
    ROOT_CAUSE_LABELS,
    STATUS_LABELS,
    available_actions,
    owner_for_domain,
    validate_transition,
)

router = APIRouter()


def _case_to_out(case: BadcaseCase) -> CaseOut:
    return CaseOut.model_validate(case)


@router.get("/meta", response_model=WorkbenchMetaOut)
def get_meta():
    return WorkbenchMetaOut(
        statuses=STATUS_LABELS,
        assignees=ASSIGNEE_LABELS,
        root_causes=ROOT_CAUSE_LABELS,
        domains=list(DOMAIN_TO_OWNER.keys()),
    )


@router.get("/stats", response_model=WorkbenchStatsOut)
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(BadcaseCase.id)).scalar() or 0
    closed = db.query(func.count(BadcaseCase.id)).filter(BadcaseCase.status == "closed").scalar() or 0

    def group_by(field):
        rows = db.query(getattr(BadcaseCase, field), func.count(BadcaseCase.id)).group_by(getattr(BadcaseCase, field)).all()
        return {str(k or "unknown"): v for k, v in rows}

    return WorkbenchStatsOut(
        total=total,
        open=total - closed,
        closed=closed,
        by_status=group_by("status"),
        by_source=group_by("source_type"),
        by_assignee=group_by("assignee"),
        by_root_cause=group_by("root_cause"),
    )


@router.post("/import", response_model=ImportResponse)
def import_cases(replace: bool = Query(False), db: Session = Depends(get_db)):
    try:
        result = import_from_local_file(db, replace=replace)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ImportResponse(**result)


def _apply_case_filters(
    q,
    *,
    status: str | None,
    assignee: str | None,
    source_type: str | None,
    root_cause: str | None,
    keyword: str | None,
):
    if status:
        q = q.filter(BadcaseCase.status == status)
    if assignee:
        q = q.filter(BadcaseCase.assignee == assignee)
    if source_type:
        q = q.filter(BadcaseCase.source_type == source_type)
    if root_cause:
        q = q.filter(BadcaseCase.root_cause == root_cause)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(
            (BadcaseCase.ask_content.like(like))
            | (BadcaseCase.diss_reason.like(like))
            | (BadcaseCase.external_key.like(like))
        )
    return q


def _cases_handled_by_user(db: Session, username: str, assignees: list[str]):
    return (
        select(CaseTransition.case_id)
        .where(
            or_(
                CaseTransition.operator == username,
                CaseTransition.from_assignee.in_(assignees),
                CaseTransition.to_assignee.in_(assignees),
            )
        )
        .distinct()
    )


@router.get("/mine", response_model=CaseListResponse)
def list_my_cases(
    scope: Literal["pending", "done", "handled"] = Query("pending"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    source_type: str | None = None,
    root_cause: str | None = None,
    keyword: str | None = None,
    username: str = Depends(get_current_username),
    db: Session = Depends(get_db),
):
    """我的待办 / 已完成 / 我经手的 — 按登录账号过滤。"""
    assignees = assignee_keys_for_user(username)
    q = db.query(BadcaseCase)

    if scope == "pending":
        q = q.filter(BadcaseCase.assignee.in_(assignees), BadcaseCase.status != "closed")
    elif scope == "done":
        handled = _cases_handled_by_user(db, username, assignees)
        q = q.filter(
            BadcaseCase.status == "closed",
            or_(
                BadcaseCase.assignee.in_(assignees),
                BadcaseCase.id.in_(handled),
            ),
        )
    else:
        handled = _cases_handled_by_user(db, username, assignees)
        q = q.filter(BadcaseCase.id.in_(handled))

    q = _apply_case_filters(
        q,
        status=status,
        assignee=None,
        source_type=source_type,
        root_cause=root_cause,
        keyword=keyword,
    )

    total = q.count()
    items = (
        q.order_by(BadcaseCase.updated_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return CaseListResponse(
        items=[_case_to_out(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/cases", response_model=CaseListResponse)
def list_cases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    assignee: str | None = None,
    source_type: str | None = None,
    root_cause: str | None = None,
    keyword: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(BadcaseCase)
    q = _apply_case_filters(
        q,
        status=status,
        assignee=assignee,
        source_type=source_type,
        root_cause=root_cause,
        keyword=keyword,
    )
    total = q.count()
    items = (
        q.order_by(BadcaseCase.updated_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return CaseListResponse(
        items=[_case_to_out(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/cases/{case_id}", response_model=CaseDetailOut)
def get_case(case_id: int, db: Session = Depends(get_db)):
    case = db.query(BadcaseCase).filter(BadcaseCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case 不存在")
    detail = CaseDetailOut.model_validate(case)
    detail.transitions = [TransitionOut.model_validate(t) for t in case.transitions]
    detail.available_actions = available_actions(case.status)
    return detail


@router.put("/cases/{case_id}", response_model=CaseOut)
def update_case(case_id: int, body: CaseUpdate, db: Session = Depends(get_db)):
    case = db.query(BadcaseCase).filter(BadcaseCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case 不存在")

    changes = body.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(case, key, value)

    db.add(
        CaseTransition(
            case_id=case.id,
            action="save",
            from_status=case.status,
            to_status=case.status,
            from_assignee=case.assignee,
            to_assignee=case.assignee,
            operator="local",
            note="本地保存编辑",
            payload=str(changes),
        )
    )
    db.commit()
    db.refresh(case)
    return _case_to_out(case)


@router.post("/cases/{case_id}/transition", response_model=CaseDetailOut)
def transition_case(case_id: int, body: CaseTransitionRequest, db: Session = Depends(get_db)):
    case = db.query(BadcaseCase).filter(BadcaseCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case 不存在")

    preset = ACTION_PRESETS.get(body.action, {})
    to_status = body.to_status or preset.get("to_status")
    to_assignee = body.to_assignee or preset.get("to_assignee")

    if not to_status:
        raise HTTPException(status_code=400, detail="缺少目标状态")

    if body.domain:
        case.domain = body.domain
        if to_status == "pending_owner" or body.action == "to_owner":
            to_assignee = owner_for_domain(body.domain)

    if body.root_cause:
        case.root_cause = body.root_cause

    try:
        validate_transition(case.status, to_status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if body.action == "to_owner" and not to_assignee:
        to_assignee = owner_for_domain(case.domain)

    from_status = case.status
    from_assignee = case.assignee

    case.status = to_status
    if to_assignee:
        case.assignee = to_assignee

    if body.batch_passed is not None:
        case.batch_passed = body.batch_passed

    if to_status == "closed":
        case.closed_at = datetime.utcnow()

    db.add(
        CaseTransition(
            case_id=case.id,
            action=body.action,
            from_status=from_status,
            to_status=to_status,
            from_assignee=from_assignee,
            to_assignee=case.assignee,
            operator=body.operator,
            note=body.note,
        )
    )
    db.commit()
    db.refresh(case)

    detail = CaseDetailOut.model_validate(case)
    detail.transitions = [TransitionOut.model_validate(t) for t in case.transitions]
    detail.available_actions = available_actions(case.status)
    return detail
