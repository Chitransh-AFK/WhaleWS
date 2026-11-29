import asyncio
from websockets.asyncio.server import serve
from health_check import health_check


async def echo(websocket):
    async for message in websocket:
        await websocket.send(message)
        print(message)

async def main():

    server = await serve(echo,"localhost",8756)
    print(".....Websocket Live......")
    await server.serve_forever()


if __name__=="__main__":
    health_check()
    print("------Intializing Websoket----")
    asyncio.run(main())
    