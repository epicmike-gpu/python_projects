import os
import time
import requests
from dashscope.audio.tts_v2 import SpeechSynthesizer  # 新版 SDK
from moviepy import *
from glob import glob
from dashscope import VideoSynthesis
from http import HTTPStatus

# 设置目录
image_dir = "./ai_characters"
video_dir = "./ai_videos"
audio_dir = "./ai_audios"
final_dir = "./final_videos"

os.makedirs(image_dir, exist_ok=True)
os.makedirs(video_dir, exist_ok=True)
os.makedirs(audio_dir, exist_ok=True)
os.makedirs(final_dir, exist_ok=True)

# 单词列表
words = ["apple", "banana", "cherry", "dog", "elephant",
         "flower", "grape", "happy", "internet", "juice"]

# 主函数
def generate_final_videos():
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("❌ DASHSCOPE_API_KEY 环境变量未设置！")
        return

  

    for i, word in enumerate(words):
        index = i + 1
        print(f"\n--- Processing character {index} ---")

        # Step 1: 获取图片路径
        image_file = [f for f in os.listdir(image_dir) if f.startswith(f"character_{index}_")][0]
        image_path = os.path.join(os.getcwd(), image_dir, image_file)
        img_url = "file://" + image_path

        # Step 2: 图生视频
        video_path = os.path.join(video_dir, f"video_character_{index}.mp4")
        generate_i2v(img_url, word, video_path, api_key)

        # Step 3: 语音合成
        audio_path = os.path.join(audio_dir, f"audio_{index}.mp3")
        generate_tts(word, audio_path, api_key)

        # Step 4: 音视频合并
        final_path = os.path.join(final_dir, f"final_character_{index}.mp4")
        merge_audio_and_add_to_video(video_path, audio_dir, final_path)

        print(f"✅ Final video saved at {final_path}")


# 图生视频
def generate_i2v(img_url, word, video_path, api_key):
    prompt = f"A realistic person clearly pronouncing '{word}' with mouth movements"
    rsp = VideoSynthesis.async_call(
        api_key=api_key,
        model="wanx2.1-i2v-turbo",
        prompt=prompt,
        img_url=img_url
    )

    if rsp.status_code != HTTPStatus.OK:
        print("Failed to create video task.")
        return

    rsp = VideoSynthesis.wait(rsp)
    if rsp.status_code == HTTPStatus.OK and rsp.output.task_status == 'SUCCEEDED':
        download_video(rsp.output.video_url, video_path)
    else:
        print("Video generation failed.")


# 下载视频
def download_video(url, path):
    response = requests.get(url)
    with open(path, 'wb') as f:
        f.write(response.content)


# 语音合成 - 使用官方推荐的 cosyvoice-v2 同步调用方式
def generate_tts(text, output_file, api_key):
    try:
        synthesizer = SpeechSynthesizer(
            model='cosyvoice-v2',  # 使用 v2 模型
            voice='female-tianmei-en-US'  # 可选其他音色，如 female-tianmei-en-US
        
        )
        
        print(f"📢 Generating speech for: '{text}'")
        audio_data = synthesizer.call(text)  # 同步调用返回二进制音频数据

        with open(output_file, 'wb') as f:
            f.write(audio_data)

        print(f"✅ TTS audio saved to: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Failed to generate speech: {e}")
        return False


# 新版：音视频合并（支持多段音频 + 静音）
def merge_audio_and_add_to_video(video_path, audio_base_dir, output_path):
    """
    合并多个音频文件并添加到视频中。

    :param video_path: 视频文件的路径。
    :param audio_base_dir: 包含音频文件夹的基目录。
    :param output_path: 输出视频的路径。
    """
    # 加载视频文件
    video_clip = VideoFileClip(video_path)

    # 初始化音频列表
    audio_clips = []

    silent_audio_start = AudioClip(lambda t: [0, 0], duration=2)
    audio_clips.append(silent_audio_start)

    # 遍历所有子目录，按数字大小排序
    audio_dirs = glob(os.path.join(audio_base_dir, "audio_for_paragraph_*"))
    audio_dirs.sort(key=lambda x: int(re.search(r'\d+', os.path.basename(x)).group()))

    # 遍历所有子目录
    for audio_dir in audio_dirs:
        # 获取当前目录的index
        index = int(os.path.basename(audio_dir).split("_")[-1])

        # 遍历目录中的所有mp3文件
        mp3_files = glob(os.path.join(audio_dir, f"paragraph_{index}_sentence_*.mp3"))
        mp3_files.sort(key=lambda x: int(re.search(r'_sentence_(\d+)', os.path.basename(x)).group(1)))

        # 遍历排序后的mp3文件列表
        for mp3_file in mp3_files:
            # 加载音频文件
            audio_clip = AudioFileClip(mp3_file)

            # 添加到音频列表
            if audio_clips:
                # 如果不是第一个音频，则在前一个音频之后添加0.3秒的静音
                silent_audio = AudioClip(lambda t: [0, 0], duration=0.3)
                audio_clips.append(silent_audio)
            audio_clips.append(audio_clip)

    # 合并所有音频片段
    final_audio = concatenate_audioclips(audio_clips)

    # 将音频添加到视频中
    video_with_audio = video_clip.with_audio(final_audio)

    # 输出带有新音频的视频文件
    video_with_audio.write_videofile(output_path, codec='libx264', audio_codec='aac')

    # 关闭剪辑对象，释放资源
    video_clip.close()
    final_audio.close()
    print(f"✅ Merged into: {output_path}")

if __name__ == '__main__':
    generate_final_videos()