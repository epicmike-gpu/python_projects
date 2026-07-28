import os
import time
import requests

from sync import Sync
from sync.common import Audio, GenerationOptions, Video
from sync.core.api_error import ApiError

# ---------- UPDATE API KEY ----------
api_key = "sk-PLBgswncQdqnyvtiGZGlEg.3EEb9qZOjyWcGdNOBKWcC41FSWIDmCN5"

# 设置文件夹路径和文件名
folder_path = "test_voice_videos"
audio_filename = "apple.mp3"
video_filename = "video_character_9.mp4"
output_video_filename = "generated_output_video.mp4"

# 构建完整文件路径
audio_file_path = os.path.join(folder_path, audio_filename)
video_file_path = os.path.join(folder_path, video_filename)
output_file_path = os.path.join(folder_path, output_video_filename)

# 检查文件是否存在
if not os.path.exists(audio_file_path):
    raise FileNotFoundError(f"Audio file {audio_file_path} not found.")
if not os.path.exists(video_file_path):
    raise FileNotFoundError(f"Video file {video_file_path} not found.")

# 初始化客户端
client = Sync(
    base_url="https://api.sync.so",
    api_key=api_key
).generations

print("Starting lip sync generation job...")

try:
    response = client.create(
        input=[Video(url=video_file_path),Audio(url=audio_file_path)],
        model="lipsync-2",
        options=GenerationOptions(sync_mode="cut_off"),
       
    )
except ApiError as e:
    print(f'Create generation request failed with status code {e.status_code} and error: {e.body}')
    exit()
except Exception as e:
    print(f"Error uploading files: {e}")
    exit()

job_id = response.id
print(f"Generation submitted successfully, job id: {job_id}")

# 轮询检查生成状态
generation = client.get(job_id)
status = generation.status
while status not in ['COMPLETED', 'FAILED']:
    print('Polling status for generation', job_id)
    time.sleep(10)
    generation = client.get(job_id)
    status = generation.status

if status == 'COMPLETED':
    output_url = generation.output_url
    print(f"Generation {job_id} completed successfully, output URL: {output_url}")

    # 下载生成的视频文件
    try:
        video_response = requests.get(output_url, stream=True)
        video_response.raise_for_status()

        with open(output_file_path, 'wb') as f:
            for chunk in video_response.iter_content(chunk_size=1024 * 1024):  # 1MB per chunk
                if chunk:
                    f.write(chunk)
        print(f"Generated video saved to {output_file_path}")
    except Exception as e:
        print(f"Failed to save the generated video: {e}")
else:
    print(f"Generation {job_id} failed.")