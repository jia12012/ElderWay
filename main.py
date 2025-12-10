from fastapi import FastAPI
from routers import route_planner, chat, asr, tts
from services.memory_store import init_db
from fastapi.staticfiles import StaticFiles


app = FastAPI(title="Elderly Route Test API")

# ===== 啟動時初始化資料庫 =====
@app.on_event("startup")
async def startup():
    await init_db()
# 掛載 router
app.include_router(route_planner.router, prefix="/route", tags=["Route"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(asr.router, prefix="/asr", tags=["ASR"])
app.include_router(tts.router, prefix="/tts", tags=["TTS"])
app.mount("/audio", StaticFiles(directory="audio"), name="audio")

@app.get("/")
def root():
    return {"message": "Elderly Route API is running!"}

# ===== Main entry =====
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=9000, reload=True)

# uvicorn main:app --reload
# uvicorn main:app --reload --host 0.0.0.0 --port 9000