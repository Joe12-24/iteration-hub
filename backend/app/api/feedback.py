from fastapi import APIRouter, Query

from app.schemas.feedback import FeedbackItemOut, FeedbackListResponse, FeedbackSyncResponse

router = APIRouter()

# P1: replace with PGSQL sync service
_STUB_ITEMS: list[FeedbackItemOut] = []


@router.get("", response_model=FeedbackListResponse)
async def list_feedback(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    triage_status: str | None = None,
    label: str | None = None,
):
    items = _STUB_ITEMS
    if triage_status:
        items = [i for i in items if i.triage_status == triage_status]
    start = (page - 1) * page_size
    end = start + page_size
    return FeedbackListResponse(items=items[start:end], total=len(items), page=page, page_size=page_size)


@router.get("/{item_id}", response_model=FeedbackItemOut)
async def get_feedback(item_id: str):
    for item in _STUB_ITEMS:
        if item.id == item_id:
            return item
    from fastapi import HTTPException

    raise HTTPException(status_code=404, detail="反馈记录不存在")


@router.post("/sync", response_model=FeedbackSyncResponse)
async def sync_feedback():
    # P1: pull from mindsearch PGSQL sys_diss + sys_conversation
    return FeedbackSyncResponse(
        synced_count=0,
        batch_id="stub-batch",
        message="P1 待实现：从 PGSQL 同步点踩数据",
    )
