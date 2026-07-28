# generate_and_save_videos.py

import os
import time
import requests

# 配置信息（请替换为你的实际信息）
ACCESS_KEY  = os.getenv("VOLC_ACCESSKEY")
SECRET_KEY  = os.getenv("VOLC_SECRETKEY")
API_URL = "https://api.volcengine.com/visual/video_speech_pro"

# 本地路径配置
IMAGE_FOLDER = "ai_characters/"               # 本地图片文件夹
VIDEO_OUTPUT_FOLDER = "output_videos/"        # 视频输出文件夹

# 英语单词列表
WORDS = ["apple", "banana", "cat", "dog", "elephant",
         "flower", "green", "happy", "ice cream", "juice"]

# 创建输出目录
os.makedirs(VIDEO_OUTPUT_FOLDER, exist_ok=True)

def generate_video(image_path, word, index):
    """
    调用火山引擎接口生成视频，并返回视频下载链接
    """
    text = f"Hello! Today we are learning the word: {word}."
    
    data = {
        "req_key": "video_speech_pro",
        "text": text,
        "voice_id": "en_us_female_01",   # 可更换为其他语音ID
        "language": "en",
        "output_format": "mp4",
        "bgm_enable": "false"
    }

    headers = {
        "X-Volc-Access-Key": ACCESS_KEY,
        "X-Volc-Secret-Key": SECRET_KEY
    }

    with open(image_path, "rb") as image_file:
        files = {
            "image": (os.path.basename(image_path), image_file, "image/jpeg")
        }

        print(f"\n🚀 正在为 '{word}' 生成视频（角色 {index + 1}）...")
        response = requests.post(
            url=API_URL,
            data=data,
            files=files,
            headers=headers
        )

        if response.status_code == 200:
            try:
                result = response.json()
                if result.get("success"):
                    video_url = result["data"].get("video_url")
                    print(f"✅ 视频生成成功：{video_url}")
                    return video_url
                else:
                    print("❌ 视频生成失败：", result.get("message"))
            except Exception as e:
                print("⚠️ JSON 解析失败：", e)
                print(response.text)
        else:
            print(f"❌ 请求失败，状态码：{response.status_code}")
            print(response.text)

    return None


def download_video(video_url, output_path):
    """
    下载视频文件到本地
    """
    print(f"⬇️ 正在下载视频：{video_url}")
    response = requests.get(video_url, stream=True)
    if response.status_code == 200:
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 1024):  # 1MB chunks
                if chunk:
                    f.write(chunk)
        print(f"💾 视频已保存至：{output_path}")
        return True
    else:
        print("❌ 视频下载失败")
        return False


def main():
    # 获取所有本地图片
    image_files = [f for f in os.listdir(IMAGE_FOLDER) if
                   f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    if not image_files:
        print("❌ 未找到任何图片，请检查 ai_characters/ 文件夹")
        return

    for i, image_file in enumerate(image_files):
        image_path = os.path.join(IMAGE_FOLDER, image_file)
        word = WORDS[i % len(WORDS)]

        # Step 1: 生成视频
        video_url = generate_video(image_path, word, i)

        if video_url:
            # Step 2: 下载视频
            video_name = f"{i+1}_{os.path.splitext(image_file)[0]}_{word}.mp4"
            output_path = os.path.join(VIDEO_OUTPUT_FOLDER, video_name)
            download_video(video_url, output_path)
        else:
            print(f"🚫 跳过第 {i+1} 个角色，无法生成视频")

        time.sleep(5)  # 防止请求频率过高

    print("\n🎉 所有视频生成完成，已保存到 output_videos/ 文件夹")


if __name__ == "__main__":
    main()