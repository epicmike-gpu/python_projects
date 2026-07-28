import os
from http import HTTPStatus
import dashscope
from dashscope.audio.tts_v2 import SpeechSynthesizer

dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")

synthesizer = SpeechSynthesizer(
    model='cosyvoice-v2',
    voice='longyingbing'
)

word = "apple"

print(f"📢 正在合成：'{word}'")
audio_data = synthesizer.call(word)

if audio_data:
    with open(f"{word}.mp3", "wb") as f:
        f.write(audio_data)
    print("✅ 成功生成音频！")
else:
    print("❌ 合成失败，请检查网络或 API Key")