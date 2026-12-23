"""Exit with 0 when a Wyoming server answers Describe with an Info event."""

import asyncio
import sys

from wyoming.client import AsyncTcpClient
from wyoming.info import Describe, Info


async def describe(host: str, port: int) -> Info:
    async with AsyncTcpClient(host, port, connect_timeout=5, read_timeout=5) as client:
        await client.write_event(Describe().event())
        event = await client.read_event()
        if event is None or not Info.is_type(event.type):
            raise RuntimeError(f"the answer to Describe is {event}")
        return Info.from_event(event)


if __name__ == "__main__":
    info = asyncio.run(describe("127.0.0.1", 8080))
    if not (info.asr or info.tts or info.wake):
        sys.exit("Info has no service")
