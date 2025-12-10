from fastapi import APIRouter, Query
from services.llm_service import chat_with_model
from services.gmap import get_route_info

router = APIRouter()

@router.get("/chat")
async def plan_route(
    session_id: str = Query(..., description="紀錄編號"),
    question: str = Query(..., description="詢問問題")
):
    """
    使用 Google Maps Directions API 回傳路線資訊
    """
    assistant_result = await chat_with_model(session_id, question)

    if assistant_result.startswith("1,"):
        assistant_result = assistant_result.replace('"', '')
        assistant_result = assistant_result[2:]
        output_type = "map"
        return {"assistant": assistant_result, "type": output_type}
    else:
        output_type = "word"
        return { "assistant": assistant_result, "type" : output_type}

