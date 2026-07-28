import os
import tos

# 从环境变量获取 AK 和 SK 信息。
ak = os.getenv('VOLC_ACCESSKEY')  # 确保环境变量已设置
sk = os.getenv('VOLC_SECRETKEY')  # 确保环境变量已设置
# your endpoint 和 your region 填写Bucket 所在区域对应的Endpoint。# 以华北2(北京)为例，your endpoint 填写 tos-cn-beijing.volces.com，your region 填写 cn-beijing。
region = "cn-beijing"
bucket = "imagesvideos"
key = "object-test"
endpoint =  f'tos-{region}.volces.com'
# your endpoint 和 your region 填写Bucket 所在区域对应的Endpoint。# 以华北2(北京)为例，your endpoint 填写 tos-cn-beijing.volces.com，your region 填写 cn-beijing。


try:
    # 创建TosClientV2对象
    client = tos.TosClientV2(ak, sk, endpoint, region)
     # 默认单次列举最多1000个对象
    #  在method里面设置，桶的文件夹下的文件，或者是需要list object 的数量
    list_out_1 = client.list_objects(bucket,"words_characters/")
    for ob in list_out_1.contents:
        image_url=("https://imagesvideos.tos-cn-beijing.volces.com/words_characters/" + ob.key)

    # 若未列举完对象，可设置可选参数marker继续列举
    if list_out_1.is_truncated:
        list_out_2 = client.list_objects(bucket, marker=list_out_1.next_marker)
        for ob in list_out_2.contents:
            print(ob.key)

    list_out_3 = client.list_objects(bucket,"words_audios/")
    for ob in list_out_3.contents:
        audio_url=("https://imagesvideos.tos-cn-beijing.volces.com/words_audios/" + ob.key)


    client.close()

except tos.exceptions.TosClientError as e:
    # 操作失败，捕获客户端异常，一般情况为非法请求参数或网络异常
    print('fail with client error, message:{}, cause: {}'.format(e.message, e.cause))
except tos.exceptions.TosServerError as e:
    # 操作失败，捕获服务端异常，可从返回信息中获取详细错误信息
    print('fail with server error, code: {}'.format(e.code))
    # request id 可定位具体问题，强烈建议日志中保存
    print('error with request id: {}'.format(e.request_id))
    print('error with message: {}'.format(e.message))
    print('error with http code: {}'.format(e.status_code))
    print('error with ec: {}'.format(e.ec))
    print('error with request url: {}'.format(e.request_url))
except Exception as e:
    print('fail with unknown error: {}'.format(e))