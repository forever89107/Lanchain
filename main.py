from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import os
from dotenv import load_dotenv
from typing import AsyncGenerator
import logging

# 載入環境變數
load_dotenv()

# 設定 logging
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="LangChain OpenAI SSE Demo")

# 初始化 ChatOpenAI
chat_model = ChatOpenAI(
    model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
    temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.3")),
    max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", "1024")),
    model_kwargs={
        "top_p": float(os.getenv("OPENAI_TOP_P", "1.0")),
        "frequency_penalty": float(os.getenv("OPENAI_FREQUENCY_PENALTY", "0.0")),
        "presence_penalty": float(os.getenv("OPENAI_PRESENCE_PENALTY", "0.0")),
    },
    streaming=True,
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    organization=os.getenv("OPENAI_ORGANIZATION") or None,
    default_headers=(
        {"OpenAI-Project": os.getenv("OPENAI_PROJECT_ID")}
        if os.getenv("OPENAI_PROJECT_ID")
        else None
    ),
)

logger.info(f"Initialized ChatOpenAI with model: {chat_model.model_name}")


async def generate_stream(query: str) -> AsyncGenerator[str, None]:
    """
    生成 SSE 串流響應
    對應 SpringAI 的 stream() 方法
    """
    try:
        logger.debug(f"Starting stream for query: {query[:50]}...")

        # 使用 LangChain 的串流功能
        async for chunk in chat_model.astream([HumanMessage(content=query)]):
            if chunk.content:
                # 對應 SpringAI 的 event("delta") 格式
                yield f"event: delta\ndata: {chunk.content}\n\n"

        # 對應 SpringAI 的最後 event("done")
        yield f"event: done\ndata: done\n\n"
        logger.debug("Stream completed successfully")

    except Exception as e:
        logger.error(f"Stream error: {str(e)}", exc_info=True)
        yield f"event: error\ndata: {str(e)}\n\n"


@app.get("/api/chat/stream")
async def stream(q: str):
    """
    串流 SSE endpoint
    對應 SpringAI 的 ChatSseController.stream()

    參數:
        q: 用戶查詢問題

    返回:
        StreamingResponse with text/event-stream
    """
    return StreamingResponse(
        generate_stream(q),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@app.get("/")
async def root():
    """健康檢查端點"""
    return {
        "status": "ok",
        "message": "LangChain OpenAI SSE Demo API",
        "endpoints": {
            "stream": "/api/chat/stream?q=your_question"
        }
    }


if __name__ == "__main__":
    import uvicorn

    # 從環境變數讀取 server 配置
    host = os.getenv("SERVER_HOST", "0.0.0.0")
    port = int(os.getenv("SERVER_PORT", "8000"))

    logger.info(f"Starting server on {host}:{port}")
    uvicorn.run(app, host=host, port=port)
