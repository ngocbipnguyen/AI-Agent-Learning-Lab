
from typing import Literal

from pydantic import Field
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.fastmcp.exceptions import ToolError
import asyncio
from mcp.server.fastmcp import Context


mcp = FastMCP("Utility Server")
mcp._mcp_server.experimental.enable_tasks()

@mcp.tool()
async def long_running_task(
    ctx: Context,
    seconds: int = 10,
) -> str:
    """Mô phỏng công việc chạy lâu và báo tiến độ."""

    for i in range(seconds):
        await asyncio.sleep(1)

        await ctx.report_progress(
            progress=i + 1,
            total=seconds,
            message=f"Đang xử lý: {i + 1}/{seconds} giây"
        )

    return f"Task hoàn thành sau {seconds} giây."

@mcp.tool()
async def calculate_with_confirmation(
    a: float,
    b: float,
    ctx: Context,
) -> str:
    """
    Yêu cầu người dùng xác nhận trước khi thực hiện phép nhân.
    """

    result = await ctx.session.elicit(
        message=f"Bạn có đồng ý thực hiện phép tính {a} × {b} không?",
        requestedSchema={
            "type": "object",
            "properties": {
                "confirmed": {
                    "type": "boolean",
                    "title": "Xác nhận phép tính",
                    "description": "Bạn có đồng ý thực hiện phép tính này không?"
                }
            },
            "required": ["confirmed"]
        }
    )

    if result.action != "accept":
        return f"Người dùng không xác nhận phép tính. Trạng thái: {result.action}"

    if not result.content or not result.content.get("confirmed"):
        return "Người dùng không đồng ý thực hiện phép tính."

    answer = a * b

    return f"Kết quả phép tính {a} × {b} = {answer}"

@mcp.tool()
def calculator(
    operation: Literal["add", "subtract", "multiply", "divide"] = Field(
        description="Phép tính: add, subtract, multiply hoặc divide."
    ),
    a: float = Field(description="Số thứ nhất."),
    b: float = Field(description="Số thứ hai.")
) -> str:
    """
    Thực hiện phép tính cộng, trừ, nhân, chia.
    """
    if operation == "add":
        result = a + b

    elif operation == "subtract":
        result = a - b

    elif operation == "multiply":
        result = a * b

    elif operation == "divide":
        if b == 0:
            raise ToolError("Không thể chia cho 0.")
        result = a / b

    else:
        raise ToolError("Phép tính không hợp lệ.")

    return str(result)


@mcp.resource(
    "calculator://guide",
    name="calculator_guide",
    description="Hướng dẫn sử dụng Calculator."
)
def calculator_guide() -> str:
    """
    Cung cấp hướng dẫn sử dụng Calculator.
    """
    return """
    Calculator hỗ trợ 4 phép tính:

    - add: Cộng
    - subtract: Trừ
    - multiply: Nhân
    - divide: Chia

    Không thể chia cho 0.
    """


if __name__ == "__main__":
    mcp.run(transport="stdio")
