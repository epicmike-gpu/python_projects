# coding=utf-8
"""
VolcEngine TTS HTTP API Demo - 批量单词转音频
此脚本演示如何使用火山引擎TTS API将多个单词转换为语音文件
"""

import base64
import json
import uuid
import requests
import os

# 从环境变量获取认证信息
ttsappid = os.getenv("VOLC_APPID")
access_token = os.getenv("VOLC_ACCESSTOKEN")

# 配置参数
cluster = "volcano_tts"
output_dir = "words_audios_list1"  # 输出目录
host = "openspeech.bytedance.com"
api_url = f"https://{host}/api/v1/tts"

# 定义音色及其对应的后缀
voice_types = {
    "BV511_streaming": "ava",          # 慵懒女声-Ava
    "BV505_streaming": "alicia",       # 议论女声-Alicia
    "BV138_streaming": "lawrence",     # 情感女声-Lawrence
    "BV027_streaming": "amelia",       # 美式女声-Amelia
    "BV503_streaming": "ariana",       # 活力女声-Ariana
    "BV504_streaming": "male"          # 活力男声-Jackson
}

# 单词列表
word_list = [
    "analyse", "analysis", "approach", "area", "assess", "assume", "authority", "available",
    "benefit", "concept", "consist", "constitute", "context", "contract", "create", "data",
    "define", "derive", "distribute", "economy", "environment", "establish", "estimate",
    "evident", "export", "factor", "finance", "formula", "function", "identify", "income",
    "indicate", "individual", "interpret", "interpretation", "involve", "issue", "labour",
    "legal", "legislate", "major", "method", "occur", "percent", "period", "policy", "principle",
    "proceed", "process", "require", "research", "respond", "role", "section", "sector",
    "significant", "similar", "source", "specific", "structure", "theory", "vary"
]

# 确保输出目录存在
os.makedirs(output_dir, exist_ok=True)

# 构建请求头
headers = {
    "Authorization": f"Bearer;{access_token}",
    "Content-Type": "application/json"
}

# 处理每个单词和每个音色
for word in word_list:
    for voice_type, suffix in voice_types.items():
        try:
            # 构建请求体
            request_json = {
                "app": {
                    "appid": ttsappid,
                    "token": access_token,
                    "cluster": cluster
                },
                "user": {
                    "uid": "388808087185088"
                },
                "audio": {
                    "voice_type": voice_type,
                    "encoding": "mp3",
                    "speed_ratio": 1.0,
                    "volume_ratio": 1.0,
                    "pitch_ratio": 1.0,
                },
                "request": {
                    "reqid": str(uuid.uuid4()),
                    "text": word,
                    "text_type": "plain",
                    "operation": "query",
                    "with_frontend": 1,
                    "frontend_type": "unitTson"
                }
            }

            # 发起请求
            print(f"Processing: {word} with {voice_type}")
            resp = requests.post(api_url, json.dumps(request_json), headers=headers)
            resp.raise_for_status()  # 检查HTTP错误

            # 保存音频文件
            if "data" in resp.json():
                audio_data = base64.b64decode(resp.json()["data"])
                output_path = os.path.join(output_dir, f"{word}_{suffix}.mp3")
                with open(output_path, "wb") as f:
                    f.write(audio_data)
                print(f"Saved: {output_path}")
            else:
                print(f"Error: No audio data in response for {word} with {voice_type}")

        except Exception as e:
            print(f"Error processing {word} with {voice_type}: {str(e)}")