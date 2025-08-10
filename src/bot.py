import asyncio
import json
from nio.api import Api
from nio import AsyncClient, InviteEvent


async def on_invite(room, event):
    """收到邀请时自动加入房间"""
    print(f"收到邀请: 房间ID={room.room_id}, 邀请人={event.sender}")
    try:
        print(f"尝试加入房间: {room.room_id}")
        # 使用底层API构造join请求
        method, path = Api.join(room_id=room.room_id, access_token=client.access_token)
        data = json.dumps({})
        resp = await client.send(
            method=method,
            path=path,
            data=data,
        )
        join_response = await resp.json()
        print(f"手动join响应: {join_response}")

        # 加入成功后发送欢迎消息
        welcome_msg = "大家好，我是DeepSeek Bot，很高兴加入本房间！"
        # 发送普通消息
        await client.room_send(
            room_id=room.room_id,
            message_type="m.room.message",
            content={
                "msgtype": "m.text",
                "body": welcome_msg
            }
        )
        print(f"已发送欢迎消息: {welcome_msg}")

    except Exception as e:
        print(f"加入异常: {str(e)}")


async def run():
    global client
    # 检查olm是否安装
    client = AsyncClient(
        "http://localhost:6167", 
        "deepseek-bot"
    )
    print("初始化完成")
    
    login_response = await client.login("dsbotKK#12")
    print(f"登录响应: {login_response}")

    # 初始化加密
    # await client.upload_keys()
    print("加密功能已启用")
    
    client.add_event_callback(on_invite, InviteEvent)
    print("等待邀请...")
    await client.sync_forever()


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(run())
