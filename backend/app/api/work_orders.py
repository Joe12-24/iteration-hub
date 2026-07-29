from fastapi import APIRouter

from app.schemas.feedback import WorkOrderOut, WorkOrderSubmit

router = APIRouter()


@router.get("/mine", response_model=list[WorkOrderOut])
async def my_work_orders():
    # P2: filter by current user role
    return []


@router.patch("/{order_id}")
async def update_work_order(order_id: str, body: WorkOrderSubmit):
    return {"id": order_id, "status": "submitted", "message": "P2 待实现"}
