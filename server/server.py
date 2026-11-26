import asyncio
from websockets.asyncio.server import serve

async def echo(websocket):
    async for message in websocket:
        await websocket.send(message)
        print(message)

async def main():
    server = await serve(echo,"localhost",8756)
    await server.serve_forever()

if __name__=="__main__":
    asyncio.run(main())