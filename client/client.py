import asyncio
import websockets
import json
from command_checker import validate_Command

def socket_termination():
    pass

async def keepalive(websocket, ping_interval=25):
    while True:
        await asyncio.sleep(ping_interval)
        try:
            # Send application-level ping to keep connection active
            await websocket.send(json.dumps({"type": "ping"}))
        except websockets.ConnectionClosed:
            break

async def send_commands():
    while True:
        command = input("Whales> ")
        if not command:
            continue
        
        isValid = validate_Command(command)
        if isValid[0]==True:
            pass

async def handle_connection():
    pass


async def main():
    async with websockets.connect("ws://localhost:8756") as websocket:
    
        heartbeat_task = asyncio.create_task(keepalive(websocket))
    
        command_handler = asyncio.create_task(send_commands())
    
        respone_handler = asyncio.create_task(handle_connection())
        
if __name__=="__main__":

    asyncio.run(main())