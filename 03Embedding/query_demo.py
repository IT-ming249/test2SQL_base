import asyncio
from uuid import uuid4

from embedding_online import EMBEDDING_DIMENSION, embed_query, generate_texts_embeddings
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue


class MyQdrantClient:
    def __init__(self, host: str, port: int, collection_name: str):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.client = AsyncQdrantClient(host=self.host, port=self.port)

    async def ensure_collection(self):
        exists = await self.client.collection_exists(collection_name=self.collection_name)
        if exists:
            await self.client.delete_collection(collection_name=self.collection_name)
        await self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=EMBEDDING_DIMENSION, distance=Distance.COSINE)
        )

    async def upsert(self, points: list[PointStruct]):
        await self.client.upsert(
            collection_name=self.collection_name,
            wait=True,
            points=points
        )

    async def query_points(self, query_point: list[float]):
        query_result = await self.client.query_points(
            collection_name=self.collection_name,
            query=query_point,
            with_payload=True,
            limit=3
        )
        points = query_result.points
        return points


async def main():
    myqdrant_client = MyQdrantClient(
        host="localhost",
        port=6333,
        collection_name="my_collection"
    )
    await myqdrant_client.ensure_collection()

    schema_texts = [
        "sales_order 表：保存销售订单信息，包括订单编号、客户编号、订单日期、订单金额。",
        "customer_info 表：保存客户基础资料，包括客户名称、地区、行业、注册日期。",
        "product_info 表：保存商品资料，包括商品名称、品牌、价格、库存数量。"
    ]

    # 建索引：document 类型
    schema_vectors = await generate_texts_embeddings(schema_texts)

    points: list[PointStruct] = []
    for schema_text, schema_vector in zip(schema_texts, schema_vectors):
        points.append(
            PointStruct(
                id=str(uuid4()),
                vector=schema_vector,
                payload={"table": schema_text}
            )
        )
    await myqdrant_client.upsert(points)

    # 查找：query 类型，且只取第一条查询向量
    query_vector = await embed_query("找出客户相关的信息表")
    queryed_points = await myqdrant_client.query_points(query_vector)
    for point in queryed_points:
        print(f"{point.score:.4f}  {point.payload}")

if __name__ == "__main__":
    asyncio.run(main())




