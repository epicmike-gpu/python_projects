from http import HTTPStatus
from urllib.parse import urlparse, unquote
from pathlib import PurePosixPath
import requests
# dashscope sdk >= 1.23.3
from dashscope import ImageSynthesis
import os
import time



# 设置保存图像的文件夹
save_folder = "./ai_characters"
if not os.path.exists(save_folder):
    os.makedirs(save_folder)


def generate_prompts():
    """Generate a list of 50 prompts with specified demographic ratios.

    Returns a list of strings containing descriptive text that varies ethnicity
    and gender according to the user's request: 20 Asians (15F/5M),
    20 Whites (15F/5M) and 10 Blacks (5F/5M).
    """
    specs = [
        ("Asian", "female", 15),
        ("Asian", "male", 5),
        ("White", "female", 15),
        ("White", "male", 5),
        ("Black", "female", 5),
        ("Black", "male", 5),
    ]

    prompts = []
    base = "realistic photography style, smiling, bright eyes, beautiful, friendly expression, high resolution"
    idx = 1
    for ethnicity, gender, count in specs:
        for _ in range(count):
            prompts.append(f"A {ethnicity} {gender}, {base}, portrait {idx}")
            idx += 1
    return prompts


# 创建并等待多个任务
def async_call_multiple(prompts):
    """Create and wait on tasks for each prompt in the provided list."""
    task_list = []

    print('----create tasks----')
    for i, prompt in enumerate(prompts, start=1):
        print(f"Creating task {i}: {prompt}")
        task_info = create_async_task(prompt)
        task_list.append(task_info)
        time.sleep(1)  # 避免请求太频繁

    print('----wait all tasks done and save images----')
    for i, task in enumerate(task_list, start=1):
        wait_async_task(task, index=i)


# 创建单个异步任务
def create_async_task(prompt):
    rsp = ImageSynthesis.async_call(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        model="wanx2.1-t2i-turbo",  # 使用合适的模型
        prompt=prompt,
        n=1,
        size='1024*1024'  # 1:1 比例
    )
    if rsp.status_code == HTTPStatus.OK:
        print("Task created successfully:", rsp.output.task_id)
    else:
        print('Failed to create task, status_code: %s, code: %s, message: %s' %
              (rsp.status_code, rsp.code, rsp.message))
    return rsp


# 等待异步任务完成并保存图片
def wait_async_task(task, index):
    max_retries = 60  # 最多尝试60次
    interval = 5      # 每次间隔5秒

    for _ in range(max_retries):
        rsp = ImageSynthesis.wait(task)
        if rsp.status_code == HTTPStatus.OK:
            status = rsp.output.task_status
            print(f"Task {index} status: {status}")

            if status == 'SUCCEEDED':
                for result in rsp.output.results:
                    file_name = PurePosixPath(unquote(urlparse(result.url).path)).parts[-1]
                    file_path = os.path.join(save_folder, f"character_{index}_{file_name}")
                    image_data = requests.get(result.url).content
                    with open(file_path, 'wb+') as f:
                        f.write(image_data)
                    print(f"Saved image {index} to {file_path}")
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


if __name__ == '__main__':
    # build required prompts according to demographics
    prompts = generate_prompts()
    print(f"Generated {len(prompts)} prompts (expected 50).")
    # verify distribution counts
    from collections import Counter
    dist = Counter([(p.split()[1], p.split()[2].strip(',')) for p in prompts])
    print("Distribution:", dist)
    # optionally inspect first few prompts
    # print(prompts[:5])

    async_call_multiple(prompts)