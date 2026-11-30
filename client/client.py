import asyncio
import websockets
import json

async def keepalive(websocket, ping_interval=25):
    while True:
        await asyncio.sleep(ping_interval)
        try:
            # Send application-level ping to keep connection active
            await websocket.send(json.dumps({"type": "ping"}))
        except websockets.ConnectionClosed:
            break

async def main():
    async with websockets.connect("ws://localhost:8756") as websocket:
        # Run heartbeat in background

        heartbeat_task = asyncio.create_task(keepalive(websocket))
        try:
        
            # Keep listening until connection is closed by server/client
            async for message in websocket:
                data = json.loads(message)
                if data.get("type") == "pong":
                    continue
                print(f"Received: {data}")
        finally:
            heartbeat_task.cancel()

def socketClosur():
    pass

if __name__=="__main__":

    asyncio.run(main())