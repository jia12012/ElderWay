from fastapi import APIRouter, Query, UploadFile, File
from services.asr_service import speech_to_text
from services.llm_service import chat_with_model

router = APIRouter()

@router.post("/asr")
async def asr_router(
    language: str = Query(..., description="選擇語言(tai/zh)"),
    audio_file: UploadFile = File(..., description="上傳錄音檔 (.wav / .m4a / .mp3)")
):
    """
    將使用者上傳的語音檔轉成文字
    """
    # 讀取檔案內容
    file_location = f"temp_{audio_file.filename}"
    with open(file_location, "wb") as f:
        f.write(await audio_file.read())

    # 呼叫語音辨識服務
    text_result = await speech_to_text(language, file_location)

    return {"language": language, "text": text_result}

@router.post("/asr_to_chat")
async def asr_chat(
    language: str = Query(..., description="選擇語言(tai/zh)"),
    audio_file: UploadFile = File(..., description="上傳錄音檔 (.wav / .m4a / .mp3)"),
    session_id: str = Query(..., description="紀錄編號"),
):
    """
    將使用者上傳的語音檔轉成文字
    """
    # 讀取檔案內容
    file_location = f"temp_{audio_file.filename}"
    with open(file_location, "wb") as f:
        f.write(await audio_file.read())

    # 呼叫語音辨識服務
    text_result = await speech_to_text(language, file_location)

    #呼叫語音助理
    assistant_result = await chat_with_model(session_id, text_result)
    if assistant_result.startswith("1,"):
        assistant_result = assistant_result.replace('"', '')
        assistant_result = assistant_result[2:]
        output_type = "map"
        return {"user": text_result, "assistant": assistant_result, "type": output_type}
    else:
        output_type = "word"
        return {"user": text_result, "assistant": assistant_result, "type" : output_type}