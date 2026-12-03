
from typing import Literal

from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError


mcp = FastMCP("Utility Server")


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
