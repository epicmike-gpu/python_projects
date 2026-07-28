#coding=utf-8
# VolcEngine TTS HTTP API Demo single audio file tts
# This script demonstrates how to use the VolcEngine TTS HTTP API to generate speech from
'''
requires Python 3.6 or later
pip install requests
'''
import base64
import json
import uuid
import requests
import os

# 填写平台申请的appid, access_token以及cluster
ttsappid = os.getenv("VOLC_APPID")  # 确保环境变量已设置
print(f"ttsappid: {ttsappid}")
access_token= os.getenv("VOLC_ACCESSTOKEN")  # 确保环境变量已设置
cluster = "volcano_tts"

voice_type = "BV138_streaming"  # 语音类型，具体可参考文档
# https://www.volcengine.com/docs/6561/97465
host = "openspeech.bytedance.com"
api_url = f"https://{host}/api/v1/tts"

header = {"Authorization": f"Bearer;{access_token}"}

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
        "text": "pineapple",
        "text_type": "plain",
        "operation": "query",
        "with_frontend": 1,
        "frontend_type": "unitTson"

    }
}

if __name__ == '__main__':
    try:
        resp = requests.post(api_url, json.dumps(request_json), headers=header)
        print(f"resp body: \n{resp.json()}")
        if "data" in resp.json():
            data = resp.json()["data"]
            file_to_save = open("test_submit.mp3", "wb")
            file_to_save.write(base64.b64decode(data))
    except Exception as e:
        e.with_traceback()
