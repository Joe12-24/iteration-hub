from fastapi import APIRouter

from app.schemas.common import LABEL_TO_ROLE
from app.schemas.feedback import TriageCreate, TriageResponse

router = APIRouter()


@router.post("", response_model=TriageResponse)
async def create_triage(body: TriageCreate):
    assigned_role = LABEL_TO_ROLE.get(body.label)
    work_order_id = f"wo-stub-{body.feedback_item_id}" if assigned_role else None
    return TriageResponse(
        id="triage-stub-1",
        feedback_item_id=body.feedback_item_id,
        label=body.label,
        assigned_role=assigned_role,
        work_order_id=work_order_id,
        message="P2 待实现：写入 DB + 飞书通知",
    )
