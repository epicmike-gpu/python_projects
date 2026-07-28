# coding:utf-8
from __future__ import print_function
import time
import requests
import os
from volcengine import visual
from volcengine.visual.VisualService import VisualService
import tos
from tos import TosClientV2
def upload_file_to_tos(file_path, bucket_name, object_key, ak, sk):
    """上传文件到TOS并返回URL"""
    
    client = TosClientV2(ak, sk, 'cn-north-1')
    client.put_object_from_file(bucket_name, object_key, file_path)
    return f"https://{bucket_name}.tos-cn-north-1.volces.com/{object_key}"

def create_avatar(image_path):
    """创建数字形象并获取resource_id"""
    form = {
        "req_key": "realman_avatar_create",  # 创建形象的接口标识
        "image_url": upload_file_to_tos(
            image_path, 
            "your-bucket-name", 
            f"avatar-images/{os.path.basename(image_path)}",
            "YOUR_AK", 
            "YOUR_SK"
        )
    }
    return "99534602-b36e-42fe-a50a-226af130bfc0"  # 示例resource_id

def generate_video(image_path, audio_path):
    """主流程：创建形象->生成视频->查询结果"""
    # 初始化服务
    visual_service = VisualService()
    visual_service.set_ak("YOUR_AK")
    visual_service.set_sk("YOUR_SK")

    # 第一步：创建数字形象
    resource_id = create_avatar(image_path)
    
    # 第二步：上传音频文件
    audio_url = upload_file_to_tos(
        audio_path,
        "your-bucket-name",
        f"audio-files/{os.path.basename(audio_path)}",
        "YOUR_AK",
        "YOUR_SK"
    )
    
    # 第三步：提交视频生成任务
    form = {
        "req_key": "realman_avatar_picture_v2",  # 普通模式
        "resource_id": resource_id,
        "audio_url": audio_url
    }
    
    resp = visual_service.cv_process(form)
    if resp['code'] != 10000:
        raise Exception(f"提交任务失败: {resp['message']}")
    
    task_id = resp['data']['task_id']
    print(f"任务已提交，task_id: {task_id}")
    
    # 第四步：轮询查询任务状态
    while True:
        query_form = {
            "req_key": "realman_avatar_picture_v2",
            "task_id": task_id
        }
        
        query_resp = visual_service.cv_process(query_form)
        if query_resp['code'] != 10000:
            raise Exception(f"查询失败: {query_resp['message']}")
        
        status = query_resp['data']['status']
        if status == "done":
            # 任务完成
            resp_data = eval(query_resp['data']['resp_data'])
            if resp_data['code'] == 0:
                video_url = resp_data['preview_url'][0]
                print(f"视频生成成功! 下载地址: {video_url}")
                return video_url
            else:
                raise Exception(f"视频生成失败: {resp_data['msg']}")
        elif status in ["in_queue", "generating"]:
            print("任务处理中，等待5秒...")
            time.sleep(5)
        else:
            raise Exception(f"任务状态异常: {status}")

if __name__ == '__main__':
    # 替换为你的实际文件路径
    image_path = "path/to/your/image.jpg"
    audio_path = "path/to/your/audio.mp3"
    
    generate_video(image_path, audio_path)