# 生成人像视频的示例代码单一图片，image和audio 视频合成
# coding:utf-8
import base64
import os
from volcengine.visual.VisualService import VisualService
import tos
import time
import requests


# 替换为你的实际信息
AK = os.getenv("VOLC_ACCESSKEY")
SK = os.getenv("VOLC_SECRETKEY")  # 确保环境变量已设置
REGION = 'cn-beijing'  # 根据你的 bucket 所在区域填写
BUCKET = 'imagesvideos'
ENDPOINT = f'https://{BUCKET}.tos-{REGION}.volces.com'

    # 轮询参数设置
POLL_INTERVAL = 10  # 轮询间隔(秒)，建议10-30秒
MAX_ATTEMPTS = 30   # 最大轮询次数（约5-10分钟）

OUTPUT_DIR = "final_videos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 初始化 TOS 客户端
client = tos.TosClientV2(
    AK,
    SK,
    REGION,
    ENDPOINT )
# 获取带签名的下载 URL（有效期为 1 小时）
def generate_presigned_url(object_key, expires_in=3600):
    try:
        url = client.pre_signed_url(
            tos.HttpMethodType.Http_Method_Get,
            bucket=BUCKET,
            key=object_key,
            expires=expires_in
        )
        return url
    except Exception as e:
        print(f"生成 {object_key} 的预签名URL失败: {e}")
        return None

# 获取 image 和 audio 的 URL
# image_url = generate_presigned_url("character_9_image.png").signed_url
# audio_url = generate_presigned_url("apple.mp3").signed_url


image_url ="https://imagesvideos.tos-cn-beijing.volces.com/ai_images/character_9_072ce5ab-c5cb-4a6e-b49e-3d55ec4f203c116469286.png"
audio_url ="https://imagesvideos.tos-cn-beijing.volces.com/ai_audios/Ubiquitous.mp3"
# 输出结果
print("Image URL:", image_url)
print("Audio URL:", audio_url)




def main():
    # 初始化客户端
    visual_service = VisualService()
    visual_service.set_ak(AK)  # 替换为你的 AK
    visual_service.set_sk(SK)  # 替换为你的 SK

 

  

   

    # 第一步：主体识别（ req_key 是realman_avatar_picture_create_role_omni）
    recognition_request = {
        "req_key": "realman_avatar_picture_create_role_omni",   
        "image_url": image_url,
    }
    recognition_result = visual_service.cv_submit_task(recognition_request)

    print("主体识别结果：", recognition_result)

    # 判断是否检测到人像（根据实际返回字段判断）
    if recognition_result.get("code") != 10000:
        print("主体识别失败")
        return

    # 第二步：提交 OmniHuman 视频生成任务
    video_request = {
        "req_key": "realman_avatar_picture_omni_v2",
        "image_url": image_url,
        "audio_url": audio_url,
    }

    submit_result = visual_service.cv_submit_task(video_request)
    print("视频生成任务提交结果：", submit_result)
    print("视频生成任务task_id：", submit_result.get("data").get("task_id"))
    task_id = submit_result.get("data").get("task_id")
    final_request = {
        "req_key":"realman_avatar_picture_omni_v2",
        "task_id":task_id
    }


    print(f"▶️ 开始轮询任务状态 (每{POLL_INTERVAL}秒检测一次)...")
    for attempt in range(MAX_ATTEMPTS):
        final_result =  visual_service.cv_get_result(final_request)

        # print("视频生成任务提交结果得到url：", final_result)

        # 检查响应是否有效
        if final_result.get('code') != 10000:
            print(f"❌ 响应异常 (尝试{attempt+1}/{MAX_ATTEMPTS}):")
            print(f"错误代码: {final_result.get('code')}, 信息: {final_result.get('message')}")
            break
        # 获取当前状态
        current_status = final_result['data']['status']
        print(f"🔄 当前状态 ({attempt+1}/{MAX_ATTEMPTS}): {current_status}")

        # 状态检查
        if current_status == "done":
            # 获取视频URL (实际字段名根据API文档确定)
            video_url = final_result['data'].get('video_url') 
            binary_data = final_result['data'].get('binary_data_base64')

            print("\n✅ 视频生成完成！")
            if video_url:
                print(f"📺 视频URL: {video_url}")
            elif binary_data:
                print(f"📦 获取到Base64编码视频数据 (长度:{len(binary_data)})")
            else:
                print(f"⚠️ 完成但未找到视频数据")
            break
        
        elif current_status in ["in_queue", "generating"]:
            # 任务正在处理中
            print(f"⏳ 任务处理中，{POLL_INTERVAL}秒后重试...")
            time.sleep(POLL_INTERVAL)
        elif current_status in ["not_found", "expired"]:
            # 任务失败状态
            print(f"\n❌ 任务失败: {current_status}")
            print(f"原因: {final_result.get('message', '请检查任务ID或重新提交')}")
            break
        else:
            # 未知状态处理
            print(f"\n⚠️ 未知状态: {current_status}")
            print("完整响应:")
            print(final_result)
            break
    else:
        # 循环正常结束（未触发break）表示超时
        print(f"\n⏱️ 轮询超时！任务在{MAX_ATTEMPTS * POLL_INTERVAL}秒内未完成")

    # 最终显示完整结果（无论成功与否）
    print("\n最终查询结果video_url:")
    print(final_result['data'].get('video_url'))

    video_url = final_result['data'].get('video_url')
    # if video_url:
    #     # 下载视频文件
    #     video_response = client.get_object(BUCKET, video_url.split('/')[-1])
    #     video_path = os.path.join(OUTPUT_DIR, f"video_{task_id}.mp4")
    #     with open(video_path, 'wb') as f:
    #         f.write(video_response.body)
    #     print(f"视频已保存到: {video_path}")
    # else:
    #     print("未获取到视频URL，无法下载视频。")
    if video_url:
        print("📥 正在从 video_url 下载视频...")
        response = requests.get(video_url)
        if response.status_code == 200:
            output_path = os.path.join(OUTPUT_DIR, "output_video10.mp4")
            with open(output_path, "wb") as f:
                f.write(response.content)
            print(f"✅ 视频已保存至: {output_path}")
        else:
            print("❌ 下载视频失败")

if __name__ == '__main__':
    main()