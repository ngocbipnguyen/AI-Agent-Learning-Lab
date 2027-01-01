
import asyncio
import functools
from concurrent.futures import ThreadPoolExecutor, TimeoutError


async def execute_tool_with_timeout(
    tool_function,
    arguments,
    timeout
):
    return await asyncio.wait_for(
        tool_function(**arguments),
        timeout=timeout
    )


def execute_sync_tool_with_timeout(
    tool_function,
    arguments,
    timeout,
    context=None
):
    executor = ThreadPoolExecutor(max_workers=1)

    try:
        if context is not None:
            call = functools.partial(
                tool_function,
                **arguments,
                context=context
            )
        else:
            call = functools.partial(
                tool_function,
                **arguments
            )

        future = executor.submit(call)

        return future.result(timeout=timeout)

    except TimeoutError:
        future.cancel()
        raise TimeoutError(
            "Synchronous Tool execution timed out."
        )

    finally:
        executor.shutdown(wait=False, cancel_futures=True)
