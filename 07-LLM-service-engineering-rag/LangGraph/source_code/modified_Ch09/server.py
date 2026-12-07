# [Colab 수정] mcp 2.x 부터 FastMCP가 MCPServer로 이름이 바뀌었습니다.
#   (기존) from mcp.server.fastmcp import FastMCP  → ModuleNotFoundError
#   (변경) from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("MyServer")

@mcp.tool()
def summarize_text(text: str) -> str:
    """긴 텍스트를 요약해 간결하게 반환합니다."""
    return text[:100] + "..."

if __name__ == "__main__":
    # [Colab 수정] mcp 2.x 에서는 host/port 를 run()에 전달합니다. (클라이언트 주소: http://localhost:8000/sse)
    mcp.run(transport="sse", host="127.0.0.1", port=8000)
