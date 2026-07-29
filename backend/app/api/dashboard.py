from fastapi import APIRouter

from app.schemas.feedback import DashboardStats

router = APIRouter()


@router.get("/stats", response_model=DashboardStats)
async def dashboard_stats():
    return DashboardStats()
