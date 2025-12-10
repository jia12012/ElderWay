import google.generativeai as genai
from services.memory_store import get_history,save_history
import asyncio

# 設定你的 API 金鑰
genai.configure(api_key="API_KEY")

# 選擇模型（例如 Gemini 1.5-pro）
model = genai.GenerativeModel("gemini-2.5-flash")

# 發送訊息
async def chat_with_model(session_id, question):
    # 讀取歷史紀錄
    history = await get_history(session_id)

    # 加入使用者的新問題
    history.append({"role": "user", "content": question})


    # 傳入 LLM（Gemini）
    prompt = ""
    for msg in history:
        role = "User" if msg["role"] == "user" else "Assistant"
        prompt += f"{role}: {msg['content']}\n"
    prompt += """你是出行系統(請叫此系統為安行寶)的語音助理，若使用者跟你說他要去的目的地，請只回傳"1,[目的地名]"，若是其他問題可以直接回答。(請用繁體中文回答)。 Assistant:"""
    response = await asyncio.to_thread(model.generate_content, prompt)
    answer = response.text.strip() if hasattr(response, "text") else str(response)

    # 將模型回覆加回歷史
    history.append({"role": "assistant", "content": answer})
    print(history)
    # 儲存更新後的歷史
    await save_history(session_id, history)

    return answer