from pathlib import Path
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from dotenv import load_dotenv
load_dotenv()

# [Colab 수정] 실행 위치(cwd)와 관계없이 이 파일 옆의 문서 폴더를 읽도록 경로를 고정
BASE_DIR = Path(__file__).resolve().parent

llama_docs = SimpleDirectoryReader(str(BASE_DIR / "llamaindex_docs")).load_data()
llama_index = VectorStoreIndex.from_documents(llama_docs)
llama_query_engine = llama_index.as_query_engine()

github_docs = SimpleDirectoryReader(str(BASE_DIR / "github_docs")).load_data()
github_index = VectorStoreIndex.from_documents(github_docs)
github_query_engine = github_index.as_query_engine()

# [Colab 수정] mcp 2.x: FastMCP → MCPServer
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("SearchServer")

@mcp.tool()
def search_llama_docs(query: str) -> str:
    """llamaindex 문서에서 질의에 맞는 내용을 검색합니다."""
    return llama_query_engine.query(query).response

@mcp.tool()
def search_github_docs(query: str) -> str:
    """깃허브 문서에서 질의에 맞는 내용을 검색합니다."""
    return github_query_engine.query(query).response

if __name__ == "__main__":
    # [Colab 수정] mcp 2.x 에서는 host/port 를 run()에 전달
    mcp.run(transport="sse", host="127.0.0.1", port=8000)
