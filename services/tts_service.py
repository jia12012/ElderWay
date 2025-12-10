import os
from yating_tts_sdk import YatingClient as ttsClient

URL = "https://tts.api.yating.tw/v2/speeches/short"
KEY = "API_KEY"
SAVE_FOLDER = "audio"

os.makedirs(SAVE_FOLDER, exist_ok=True)

client = ttsClient(URL, KEY)

async def generate_tts_audio(text: str, filename: str):
    """
    使用雅婷文字轉語音生成 mp3
    """

    FILE_PATH = os.path.join(SAVE_FOLDER, filename)

    try:
        client.synthesize(
            text,
            ttsClient.TYPE_TEXT,
            ttsClient.MODEL_TAI_FEMALE_1,
            1.0,   # Speed
            1.0,   # Pitch
            1.0,   # Energy
            ttsClient.ENCODING_MP3,
            ttsClient.SAMPLE_RATE_16K,
            FILE_PATH.replace(".mp3", "")   # 不含副檔名，如 FILE_NAME
        )
        return FILE_PATH

    except Exception as err:
        print("TTS Error:", err)
        return None
