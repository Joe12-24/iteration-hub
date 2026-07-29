from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.services.pgsql_dump_parser import parse_pgsql_dump

router = APIRouter()

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_DATA_FILES = (_PROJECT_ROOT / "1.xlsx", _PROJECT_ROOT / "1.txt")


class PgsqlPreviewResponse(BaseModel):
    columns: list[str]
    rows: list[dict[str, str]]
    total: int
    source: str


def _load_dump() -> tuple[str, str, list[str], list[dict[str, str]]]:
    for path in _DATA_FILES:
        if path.is_file() and path.stat().st_size > 0:
            text = path.read_text(encoding="utf-8")
            columns, rows = parse_pgsql_dump(text)
            if columns and rows:
                return str(path), path.name, columns, rows
    raise HTTPException(
        status_code=404,
        detail="未找到 1.xlsx / 1.txt 或文件为空，请将数据保存到项目根目录",
    )


@router.get("", response_model=PgsqlPreviewResponse)
async def get_pgsql_preview(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
):
    source_path, source_name, columns, rows = _load_dump()
    start = (page - 1) * page_size
    end = start + page_size
    return PgsqlPreviewResponse(
        columns=columns,
        rows=rows[start:end],
        total=len(rows),
        source=source_name,
    )
