import asyncio
import json
import os
from nio.api import Api
from nio import AsyncClient, InviteEvent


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
    await client.sync(timeout=30000, full_state=True)  # Wait for sync to complete

async def run():
    global client
    # 检查olm是否安装
    # 确保存储目录存在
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

    client.load_store()
    await client.keys_upload()
    client.add_event_callback(on_invite, InviteEvent)
    print("等待邀请...")
    await client.sync_forever()


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(run())
