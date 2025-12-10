from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.tts_service import generate_tts_audio
import uuid
import os

router = APIRouter()

class TTSRequest(BaseModel):
    text: str

@router.post("/tts")
async def tts_endpoint(request: TTSRequest):
    """
    接受文字 → 生成語音檔 → 回傳檔案 URL
    """

    if not request.text or request.text.strip() == "":
        raise HTTPException(status_code=400, detail="文字不可為空")

    # 建立唯一檔名
    file_name = f"tts_{uuid.uuid4().hex}.mp3"

    # 呼叫 TTS Service
    file_path = await generate_tts_audio(request.text, file_name)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=500, detail="語音生成失敗")

    # 回傳 URL（給前端播放）
    return {
        "audio_url": f"http://172.20.10.3:9000/audio/{file_name}"
    }
