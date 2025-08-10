import asyncio
import json
import os
from nio.api import Api

from nio import AsyncClient, InviteEvent, RoomMessageText


async def on_invite(room, event):
    """收到邀请时自动加入房间"""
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
    await client.sync(timeout=30000, full_state=True)

async def on_message(room, event):
    """处理收到的消息"""
    if event.sender == client.user_id:  # 忽略自己发送的消息
        return
    
    print(f"收到来自 {event.sender} 的消息: {event.body}")
    
async def run():
    global client
    store_path = "./store"
    os.makedirs(store_path, exist_ok=True)

    client = AsyncClient(
        "http://localhost:6167",
        "deepseek-bot",
        store_path=store_path
    )
    print("初始化完成")
    
    login_response = await client.login("dsbotKK#12")
    print(f"登录响应: {login_response}")

    client.add_event_callback(on_invite, InviteEvent)
    client.add_event_callback(on_message, RoomMessageText)
    print("等待消息...")
    await client.sync_forever()


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(run())
