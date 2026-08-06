"""Import badcases from local 1.xlsx / 1.txt into SQLite."""

from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import BadcaseCase, CaseTransition
from app.services.pgsql_dump_parser import parse_pgsql_dump
from app.services.workbench_workflow import initial_routing, owner_for_domain

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_FILES = (PROJECT_ROOT / "1.xlsx", PROJECT_ROOT / "1.txt")


def _load_export_text() -> tuple[str, str]:
    for path in DATA_FILES:
        if path.is_file() and path.stat().st_size > 0:
            return path.read_text(encoding="utf-8"), path.name
    raise FileNotFoundError("未找到 1.xlsx 或 1.txt，请放到项目根目录")


def _guess_source_type(row: dict[str, str]) -> str:
    diss = (row.get("点踩原因") or "").strip()
    bad_type = (row.get("bad case类型") or "").strip()
    if diss or "点踩" in bad_type:
        return "diss"
    if "订阅" in bad_type:
        return "subscribe"
    return "diss"


def _rewrite_matches_original(row: dict[str, str]) -> bool:
    ask = (row.get("对话内容") or "").strip()
    session_name = (row.get("会话名称") or "").strip()
    if ask and session_name and ask == session_name:
        return True
    raw_json = row.get("对话json") or ""
    if ask and ask in raw_json and '"role":"user"' in raw_json:
        return True
    return False


def import_from_local_file(db: Session, *, replace: bool = False) -> dict[str, int]:
    text, source_name = _load_export_text()
    columns, rows = parse_pgsql_dump(text)
    if not rows:
        return {"imported": 0, "skipped": 0, "source": source_name}

    if replace:
        db.query(CaseTransition).delete()
        db.query(BadcaseCase).delete()
        db.commit()

    imported = 0
    skipped = 0

    for row in rows:
        external_key = (row.get("问题编号") or row.get("requestId") or row.get("对话编号") or "").strip()
        if not external_key:
            skipped += 1
            continue

        existing = db.query(BadcaseCase).filter(BadcaseCase.external_key == external_key).first()
        if existing:
            skipped += 1
            continue

        source_type = _guess_source_type(row)
        domain = (row.get("Domain") or row.get("@的Domain") or "").strip() or None
        rewrite_match = _rewrite_matches_original(row)
        status, assignee, root_cause = initial_routing(source_type, rewrite_match, domain)

        if status == "pending_owner" or (status == "pending_gaoju" and (row.get("初步分析结果") or "").find("召回") >= 0):
            assignee = owner_for_domain(domain)

        case = BadcaseCase(
            external_key=external_key,
            source_type=source_type,
            status=status,
            assignee=assignee if status != "pending_owner" else owner_for_domain(domain),
            root_cause=root_cause,
            domain=domain,
            domain_field=row.get("@的Domain"),
            ask_content=row.get("对话内容"),
            answer_content=row.get("回答内容"),
            diss_reason=row.get("点踩原因"),
            analysis_result=row.get("初步分析结果"),
            owner_note=row.get("业务分析"),
            fix_result=row.get("修复结果"),
            faq_draft=row.get("业务确认") or "",
            workflow_note="",
            request_id=row.get("requestId"),
            conversation_id=row.get("对话编号"),
            chat_link=row.get("会话link"),
            raw_json=row.get("对话json"),
            raw_payload=json.dumps(row, ensure_ascii=False),
        )
        db.add(case)
        db.flush()

        db.add(
            CaseTransition(
                case_id=case.id,
                action="import",
                from_status="",
                to_status=case.status,
                from_assignee=None,
                to_assignee=case.assignee,
                operator="system",
                note=f"从 {source_name} 导入；来源={source_type}",
            )
        )
        imported += 1

    db.commit()
    return {"imported": imported, "skipped": skipped, "source": source_name, "columns": len(columns)}
