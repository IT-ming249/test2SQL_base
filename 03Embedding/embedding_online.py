import asyncio
import os
from pathlib import Path
from typing import Literal

import dashscope
from dotenv import load_dotenv
from loguru import logger

# 读取与本文件同级的 .env（不依赖启动时所在的目录）
load_dotenv(Path(__file__).with_name(".env"))

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "qwen3.7-text-embedding")
EMBEDDING_DIMENSION = int(os.getenv("EMBEDDING_DIMENSION", "1024"))
EMBEDDING_BATCH_SIZE = int(os.getenv("EMBEDDING_BATCH_SIZE", "20"))


async def generate_texts_embeddings(
    texts: list[str],
    text_type: Literal["query", "document"] = "document",
) -> list[list[float]]:
    """把一批文本转成稠密向量，返回顺序与输入一致。

    text_type: 建索引用 "document"，检索用 "query"（模型内部用不同前缀编码，
    两边必须按用途区分，否则召回质量会下降）。
    """
    if not texts:
        return []
    if not DASHSCOPE_API_KEY:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY，请检查 03Embedding/.env")

    vectors: list[list[float]] = []
    for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        batch = texts[start:start + EMBEDDING_BATCH_SIZE]
        response = await asyncio.to_thread(
            dashscope.TextEmbedding.call,
            model=EMBEDDING_MODEL,
            input=batch,
            dimension=EMBEDDING_DIMENSION,
            text_type=text_type,
            api_key=DASHSCOPE_API_KEY,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"embedding 调用失败: {response.status_code} {response.code} {response.message}"
            )
        items = response.output["embeddings"]
        vectors.extend(item["embedding"] if isinstance(item, dict) else item for item in items)

    if len(vectors) != len(texts):
        raise RuntimeError(f"向量数量不匹配: 期望 {len(texts)}，实际 {len(vectors)}")
    dims = {len(v) for v in vectors}
    if dims != {EMBEDDING_DIMENSION}:
        raise RuntimeError(f"向量维度异常: 期望 {EMBEDDING_DIMENSION}，实际 {dims}")
    return vectors


async def embed_query(text: str) -> list[float]:
    """单条查询文本的向量（检索时用这个，不要用 document 类型）。"""
    vectors = await generate_texts_embeddings([text], text_type="query")
    return vectors[0]


if __name__ == "__main__":
    embeddings = asyncio.run(generate_texts_embeddings(["你好"]))
    logger.info(f"共 {len(embeddings)} 条，维度 {len(embeddings[0])}")
