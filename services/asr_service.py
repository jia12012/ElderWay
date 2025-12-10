from transformers import pipeline
from pydub import AudioSegment
import os

pipe_tai = pipeline(
    "automatic-speech-recognition",
    model="NUTN-KWS/Whisper-Taiwanese-model-v0.5",
    device=0
)

pipe_zh = pipeline(
    "automatic-speech-recognition",
    model="openai/whisper-small",
    device=0
)

async def speech_to_text(language: str, audio_file: str):
    # 若不是 wav，自動轉檔
    if not audio_file.endswith(".wav"):
        tmp_wav = audio_file.rsplit(".", 1)[0] + ".wav"
        sound = AudioSegment.from_file(audio_file)
        sound.export(tmp_wav, format="wav")
        audio_file = tmp_wav

    if language=="tai":
        result = pipe_tai(audio_file, generate_kwargs={"language": "zh", "task": "transcribe"})
    else:
        result = pipe_zh(audio_file, generate_kwargs={"language": "zh", "task": "transcribe"})

    # 移除暫存檔（若有轉檔）
    if audio_file.endswith(".wav") and os.path.exists(audio_file):
        os.remove(audio_file)

    return result["text"]