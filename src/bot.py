from nio import AsyncClient, InviteEvent, RoomMessageText
from nio.responses import JoinResponse
import asyncio
import json
from nio.api import Api

async def on_invite(room, event):
    """收到邀请时自动加入房间"""
    print(f"收到邀请: 房间ID={room.room_id}, 邀请人={event.sender}")
    try:
        print(f"尝试加入房间: {room.room_id}")
        join_url = f"{client.homeserver}/_matrix/client/v3/join/{room.room_id}"

        # 使用底层API构造join请求
        method, path = Api.join(room_id=room.room_id, access_token=client.access_token)
        data = json.dumps({})
        resp = await client.send(
            method=method,
            path=path,
            data=data,
            # response_class=JoinResponse
        )
        join_response = await resp.json()
        print(f"手动join响应: {join_response}")
    except Exception as e:
        print(f"加入异常: {str(e)}")

async def run():
    global client
    client = AsyncClient("http://localhost:6167", "deepseek-bot")
    print("初始化完成")
    
    login_response = await client.login("dsbotKK#12")
    print(f"登录响应: {login_response}")
    
    client.add_event_callback(on_invite, InviteEvent)
    print("等待邀请...")
    await client.sync_forever()

if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(run())
