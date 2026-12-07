
import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient

from mcp.server.fastmcp import FastMCP, Context
from mcp import types
# Load file .env tại thư mục gốc repository
ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / ".env")

# Logging
LOG_DIR = ROOT_DIR / "projects" / "mcp_assistant" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "news_server.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)

logger = logging.getLogger("news_server")

# Khởi tạo MCP Server
mcp = FastMCP("Technology News Server")


@mcp.tool()
async def analyze_news_with_sampling(
    text: str,
    ctx: Context,
) -> str:
    """
    Phân tích nội dung tin tức bằng MCP Sampling.
    """

    result = await ctx.session.create_message(
        messages=[
            types.SamplingMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text=f"Phân tích nội dung tin tức sau:\n{text}",
                ),
            )
        ],
        max_tokens=500,
        system_prompt=(
            "Bạn là chuyên gia phân tích tin tức công nghệ. "
            "Hãy phân tích nội dung, xác định thông tin quan trọng, "
            "tác động và những điểm cần lưu ý."
        ),
        include_context="none",
        temperature=0.2,
    )

    logger.info(
        "Sampling response received from Client"
    )

    if isinstance(result, types.CreateMessageResult):
        if isinstance(result.content, types.TextContent):
            logger.info(
                "Sampling result returned to Host | Characters: %s",
                len(result.content.text),
            )
            return result.content.text

    return "Sampling không trả về nội dung văn bản."

@mcp.prompt()
def research_news(topic: str) -> str:
    """
    Tạo hướng dẫn nghiên cứu tin tức công nghệ.
    """
    return f"""
    Bạn là chuyên gia nghiên cứu tin tức công nghệ.

    Chủ đề cần nghiên cứu: {topic}

    Nhiệm vụ:
    1. Tìm kiếm các tin tức mới nhất về chủ đề.
    2. Phân tích nội dung các tin tức.
    3. Xác định những thông tin quan trọng.
    4. Tổng hợp kết quả rõ ràng.
    5. Đính kèm đường dẫn nguồn.

    Không tự bịa thông tin.
    Nếu không xác minh được thông tin, hãy nói rõ.
    """


@mcp.tool()
def search_news(
    query: str,
    max_results: int = 5
) -> str:
    """
    Tìm kiếm tin tức công nghệ trên Internet bằng Tavily.

    Args:
        query: Chủ đề hoặc từ khóa cần tìm kiếm.
        max_results: Số lượng kết quả mong muốn, từ 1 đến 20.
    """

    # Validate input
    if not query or not query.strip():
        return "Lỗi: Query không được để trống."

    if not isinstance(max_results, int) or not 1 <= max_results <= 20:
        return "Lỗi: max_results phải là số nguyên từ 1 đến 20."

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        logger.error("Missing TAVILY_API_KEY")
        return "Lỗi: Chưa cấu hình dịch vụ tìm kiếm."

    try:
        client = TavilyClient(api_key=api_key)

        response = client.search(
            query=query.strip(),
            topic="news",
            time_range="week",
            max_results=max_results,
        )

        results = response.get("results", [])

        logger.info(
            "News search completed | Query: %s | Results: %s",
            query,
            len(results),
        )

        for index, item in enumerate(results, start=1):
            logger.info(
                "Result %s | Title: %s | URL: %s | Published: %s",
                index,
                item.get("title"),
                item.get("url"),
                item.get("published_date"),
            )

        return json.dumps(
            results,
            ensure_ascii=False,
            indent=2,
        )

    except Exception:
        logger.exception("News search failed")
        return "Lỗi: Không thể tìm kiếm tin tức lúc này."


if __name__ == "__main__":
    mcp.run(transport="stdio")
