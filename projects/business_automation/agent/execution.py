import asyncio


async def execute_tool_with_timeout(
    tool_function,
    arguments,
    timeout
):
    return await asyncio.wait_for(
        tool_function(**arguments),
        timeout=timeout
    )