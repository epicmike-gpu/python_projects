import os
import time
from http import HTTPStatus
from dashscope import VideoSynthesis

# 设置 API Key 和图片目录
api_key = os.getenv("DASHSCOPE_API_KEY")
image_dir = "./ai_characters"
save_video_folder = "./ai_videos"

# 创建保存视频的目录
if not os.path.exists(save_video_folder):
    os.makedirs(save_video_folder)

# 每个角色要念的英文单词
words_to_speak = [
    "apple", "banana", "cherry", "dog", "elephant",
    "flower", "grape", "happy", "internet", "juice"
]

# 图生视频主函数
def generate_videos_from_images():
    task_list = []

    print('----create video tasks----')
    for i in range(1, 11):  # 假设生成了10张人物图片
        image_path = os.path.join(image_dir, f"character_{i}_*.png")  # 根据实际命名修改
        image_file = [f for f in os.listdir(image_dir) if f.startswith(f"character_{i}_")][0]
        img_url = "file://" + os.path.join(os.getcwd(), image_dir, image_file)

        word = words_to_speak[i - 1]
        prompt = f"A person clearly pronouncing the word '{word}' with mouth movement."

        print(f"Creating video task {i}: {prompt}")
        task_info = create_async_video_task(img_url, prompt, i)
        task_list.append((i, task_info))
        time.sleep(1)  # 避免请求太频繁

    print('----wait all video tasks done and save videos----')
    for index, task in task_list:
        wait_async_video_task(task, index)


# 创建单个视频任务
def create_async_video_task(img_url, prompt, index):
    rsp = VideoSynthesis.async_call(
        api_key=api_key,
        model="wanx2.1-i2v-turbo",
        prompt=prompt,
        img_url=img_url
    )
    if rsp.status_code == HTTPStatus.OK:
        print(f"Task {index} created successfully:", rsp.output.task_id)
    else:
        print(f'Failed to create task {index}, status_code: {rsp.status_code}, code: {rsp.code}, message: {rsp.message}')
    return rsp


# 等待视频任务完成并保存结果
def wait_async_video_task(task, index):
    max_retries = 60
    interval = 5

    for _ in range(max_retries):
        rsp = VideoSynthesis.wait(task)
        if rsp.status_code == HTTPStatus.OK:
            status = rsp.output.task_status
            print(f"Task {index} status: {status}")

            if status == 'SUCCEEDED':
                video_url = rsp.output.video_url
                file_name = f"video_character_{index}.mp4"
                file_path = os.path.join(save_video_folder, file_name)
                download_video(video_url, file_path)
                print(f"Saved video {index} to {file_path}")
                break
            elif status == 'FAILED':
                print(f"Task {index} failed.")
                break
        else:
            print(f"Error checking task {index}, status_code: {rsp.status_code}, message: {rsp.message}")
            break

        time.sleep(interval)
    else:
        print(f"Task {index} timed out.")


# 下载视频文件
def download_video(url, path):
    import requests
    response = requests.get(url)
    with open(path, 'wb') as f:
        f.write(response.content)


if __name__ == '__main__':
    generate_videos_from_images()