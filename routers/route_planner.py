from fastapi import APIRouter, Query
from services.gmap import get_route_info

router = APIRouter()

@router.get("/plan")
async def plan_route(
    origin: str = Query(..., description="出發地點"),
    destination: str = Query(..., description="目的地")
):
    """
    使用 Google Maps Directions API 回傳路線資訊
    """
    return await get_route_info("政治大學", destination)
