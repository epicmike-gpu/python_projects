import os
import time
import requests
import tos
from volcengine.visual.VisualService import VisualService

# 配置常量
AK = os.getenv('VOLC_ACCESSKEY')  # 火山引擎AK
SK = os.getenv('VOLC_SECRETKEY')  # 火山引擎SK
AK_ONE = os.getenv('VOLC_ACCESSKEY_ONE')  # 火山引擎AK
SK_ONE = os.getenv('VOLC_SECRETKEY_ONE')  # 火山引擎SK

REGION = "cn-beijing"
BUCKET = "imagesvideos"
IMAGE_PREFIX = "words_characters/"
AUDIO_PREFIX = "words_audios/"
OUTPUT_DIR = "./output_videos"
POLL_INTERVAL = 10  # 秒
MAX_ATTEMPTS = 60    # 最大轮询次数 (10分钟)
TOS_ENDPOINT = f'tos-{REGION}.volces.com'

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_tos_objects(prefix):
    """获取TOS指定前缀下的所有对象URL列表"""
    client = tos.TosClientV2(AK, SK, TOS_ENDPOINT, REGION)
    objects = []
    next_marker = ""
    
    while True:
        resp = client.list_objects(BUCKET, prefix=prefix, marker=next_marker)
        for obj in resp.contents:
            objects.append(f"https://{BUCKET}.{TOS_ENDPOINT}/{obj.key}")
        
        if not resp.is_truncated:
            break
        next_marker = resp.next_marker
    
    client.close()
    return objects

def match_assets(image_urls, audio_urls):
    """
    匹配图片和音频资源：
    - 一个图片可以对应多个音频文件
    - 匹配规则: 音频文件名以图片文件名开头
    """
    # 构建图片文件名到URL的映射
    image_map = {}
    for url in image_urls:
        filename = os.path.splitext(os.path.basename(url))[0]
        image_map[filename] = url
        print(f"📷 图片映射: {filename} -> {url}")
    # 构建匹配列表: (图片URL, 音频URL, 输出文件名)
    matched_pairs = []
    
    for audio_url in audio_urls:
        audio_filename = os.path.splitext(os.path.basename(audio_url))[0]
        
        # 尝试匹配所有可能的图片前缀
        for img_prefix in image_map:
            if audio_filename.endswith("_"+img_prefix):
                # 使用音频文件名作为输出文件名
                output_name = f"{audio_filename}.mp4"
                matched_pairs.append((image_map[img_prefix], audio_url, output_name))
    
    return matched_pairs

def generate_video(visual_service, image_url, audio_url):
    """生成并返回视频URL"""
    # 1. 主体识别
    recognition_request = {
        "req_key": "realman_avatar_picture_create_role_omni",
        "image_url": image_url,
    }
    recognition_result = visual_service.cv_submit_task(recognition_request)
    
    if recognition_result.get("code") != 10000:
        print(f"❌ 主体识别失败: {recognition_result.get('message')}")
        return None

    # 2. 提交视频生成任务
    video_request = {
        "req_key": "realman_avatar_picture_omni_v2",
        "image_url": image_url,
        "audio_url": audio_url,
    }
    submit_result = visual_service.cv_submit_task(video_request)
    
    if submit_result.get("code") != 10000:
        print(f"❌ 任务提交失败: {submit_result.get('message')}")
        return None
    
    task_id = submit_result["data"]["task_id"]
    print(f"▶️ 任务已提交 | 图片: {os.path.basename(image_url)} | 音频: {os.path.basename(audio_url)} | TaskID: {task_id}")

    # 3. 轮询任务结果
    for _ in range(MAX_ATTEMPTS):
        task_result = visual_service.cv_get_result({
            "req_key": "realman_avatar_picture_omni_v2",
            "task_id": task_id
        })
        
        # 检查响应状态码
        if task_result.get('code') != 10000:
            print(f"⚠️ 查询失败: {task_result.get('message')}")
            time.sleep(POLL_INTERVAL)
            continue
            
        status = task_result["data"].get("status", "unknown")
        if status == "done":
            video_url = task_result["data"].get("video_url")
            if video_url:
                print(f"✅ 视频生成成功 | TaskID: {task_id}")
                return video_url
            else:
                print(f"⚠️ 任务完成但未返回视频URL | TaskID: {task_id}")
                return None
        
        elif status in ["in_queue", "generating"]:
            time.sleep(POLL_INTERVAL)
        else:
            print(f"❌ 任务失败: {status} | TaskID: {task_id}")
            return None
    
    print(f"⏱️ 任务超时 | TaskID: {task_id}")
    return None

def download_video(video_url, output_path):
    """下载视频到本地"""
    try:
        response = requests.get(video_url, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except Exception as e:
        print(f"❌ 下载失败: {str(e)}")
        return False

def main():



    # 初始化视觉服务
    visual_service = VisualService()
    visual_service.set_ak(AK_ONE)
    visual_service.set_sk(SK_ONE)

    # 步骤1: 获取TOS资源
    print("🔍 正在从TOS获取资源列表...")
    image_urls = get_tos_objects(IMAGE_PREFIX)
    audio_urls = get_tos_objects(AUDIO_PREFIX)
    print(f"📷 发现图片: {len(image_urls)}张 | 🎵 发现音频: {len(audio_urls)}个")

    # 步骤2: 匹配资源
    matched_pairs = match_assets(image_urls, audio_urls)
    print(f"🔗 成功匹配: {len(matched_pairs)}对资源")

    success_count = 0
    failure_count = 0
    start_from = 311  # 从第95个任务开始

    # 步骤3: 批量生成视频
    for idx, (img_url, audio_url, output_name) in enumerate(matched_pairs, 1):
        print(f"\n🚀 处理进度: {idx}/{len(matched_pairs)}")
        print(f"  图片: {os.path.basename(img_url)}")
        print(f"  音频: {os.path.basename(audio_url)}")
        print(f"  输出: {output_name}")

        if idx < start_from:
            print(f"⏭️ 跳过任务 {idx}/{len(matched_pairs)} (根据起始位置设置)")
            continue
        
        # 生成视频
        video_url = generate_video(visual_service, img_url, audio_url)
        if not video_url:
            continue
        
        # 下载视频
        output_path = os.path.join(OUTPUT_DIR, output_name)
        
        if download_video(video_url, output_path):
            print(f"💾 视频已保存至: {output_path}")




        

if __name__ == '__main__':
    start_time = time.time()
    main()
    print(f"🕒 总耗时: {time.time()-start_time:.2f}秒")