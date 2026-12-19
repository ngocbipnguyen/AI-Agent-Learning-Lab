import asyncio
import json


async def slow_tool():
    print("\n[TOOL EXECUTION]")
    print("Slow tool is running...")

    await asyncio.sleep(10)

    return json.dumps({
        "status": "success",
        "message": "Slow tool completed"
    }, ensure_ascii=False)