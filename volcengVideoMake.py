"""
火山引擎AI视频生成工具
功能：将英语单词转换为由虚拟人物朗读的视频
"""

import os
import json
import time
import requests
from pathlib import Path
from typing import List, Dict

# ==================== 配置信息 ====================
# 请先在火山引擎控制台获取以下信息
TTS_API_URL = "https://open.volcengineapi.com/api/v1/services/aigc/text_to_speech/synthesis"
VIDEO_GEN_API_URL = "https://open.volcengineapi.com/api/v1/services/aigc/image-generation/generation"
AUTHORIZATION =  os.getenv("VOLC_ACCESSTOKEN")   # 替换为你的授权token
ACCESS_KEY = os.getenv("VOLC_ACCESSKEY")           # 替换为你的AccessKey
SECRET_KEY =  os.getenv("VOLC_SECRETKEY")              # 替换为你的SecretKey

# 文件路径配置
CHARACTER_DIR = Path("./ai_characters")  # 头像图片目录
AUDIO_DIR = Path("output/audio")            # 音频输出目录
VIDEO_DIR = Path("output/videos")           # 视频输出目录

# 创建必要目录
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)

# 英语单词列表（示例）
WORD_LIST = [
    "apple", "beautiful", "children",
    "dangerous", "excellent", "fantastic",
    "government", "happiness", "international",
    "knowledge"
]

def get_image_files() -> List[Path]:
    """从指定目录获取前10个图像文件"""
    image_files = []
    for file in CHARACTER_DIR.iterdir():
        if file.suffix.lower() in ['.jpg', '.png', '.jpeg']:
            image_files.append(file)
            if len(image_files) >= 10:
                break
    return image_files

def text_to_speech(word: str, output_path: Path):
    """
    使用火山引擎TTS服务将文本转换为语音
    
    参数：
        word: 要转换的英文单词
        output_path: 输出音频文件路径
    """
    headers = {
        "Authorization": AUTHORIZATION,
        "Content-Type": "application/json"
    }
    
    payload = {
        "app": {
            "appid": "text_to_speech_appid",
            "token": "text_to_speech_token",
            "cluster": "volcano_tts"
        },
        "user": {
            "uid": "1234567890"
        },
        "audio": {
            "voice_type": "en_us_001",
            "encoding": "mp3",
            "speed_ratio": 1.0,
            "volume_ratio": 1.0,
            "pitch_ratio": 1.0
        },
        "request": {
            "reqid": f"unique-{int(time.time())}",
            "text": word,
            "text_type": "plain",
            "operation": "query"
        }
    }
    
    try:
        response = requests.post(TTS_API_URL, headers=headers, json=payload)
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"音频生成成功: {output_path}")
        else:
            print(f"TTS API错误: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"音频生成失败: {str(e)}")

def generate_avatar_video(image_path: Path, audio_path: Path, output_path: Path):
    """
    使用火山引擎视觉内容生成API创建带口型的视频
    
    参数：
        image_path: 输入头像图片路径
        audio_path: 输入音频文件路径
        output_path: 输出视频路径
    """
    # 实际实现需要根据火山引擎API文档构造请求
    # 这里仅提供概念性框架
    headers = {
        "Authorization": AUTHORIZATION,
        "Content-Type": "application/json"
    }
    
    # 示例请求体结构（需根据实际API文档调整）
    payload = {
        "image_url": image_path.as_uri(),
        "audio_url": audio_path.as_uri(),
        "avatar_mode": "realman_avatar_picture_loopy",
        "output_format": "mp4",
        "callback_url": ""
    }
    
    try:
        # 注意：真实场景需要先上传文件到火山引擎服务器
        response = requests.post(VIDEO_GEN_API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            # 处理响应数据，可能需要异步下载结果
            result = response.json()
            video_url = result.get("video_url")
            
            # 下载视频
            video_data = requests.get(video_url).content
            with open(output_path, 'wb') as f:
                f.write(video_data)
                
            print(f"视频生成成功: {output_path}")
        else:
            print(f"视频生成失败: {response.status_code}, {response.text}")
            
    except Exception as e:
        print(f"视频生成出错: {str(e)}")

def main():
    """主程序流程"""
    # 获取头像图片
    image_files = get_image_files()
    if len(image_files) < 10:
        print(f"警告：只找到{len(image_files)}张有效头像图片")
    
    # 为每个单词生成音频和视频
    for i, (word, image_file) in enumerate(zip(WORD_LIST, image_files), 1):
        print(f"\n处理第{i}个单词: {word}")
        
        # 定义文件路径
        audio_path = AUDIO_DIR / f"{word}.mp3"
        video_path = VIDEO_DIR / f"{word}.mp4"
        
        # 生成音频
        text_to_speech(word, audio_path)
        
        # 生成视频
        generate_avatar_video(image_file, audio_path, video_path)
        
        print(f"已完成第{i}个视频生成")

if __name__ == "__main__":
    main()