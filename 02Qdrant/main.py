import asyncio

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue


class QdrantClient:
    def __init__(self, host: str, port: int, collection_name: str):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.client = AsyncQdrantClient(host=self.host, port=self.port)

    async def ensure_collection(self):
        exists = await self.client.collection_exists(collection_name=self.collection_name)
        if not exists:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=4, distance=Distance.DOT)
            )

    async def upsert(self, points: list[PointStruct]):
        await self.client.upsert(
            collection_name=self.collection_name,
            wait=True,
            points=points
        )

    async def search(self, query: list[float], query_filter: Filter = None, with_payload: bool = True, limit: int = 3):
        search_result = (
            await self.client.query_points(
                collection_name=self.collection_name,
                query=query,
                query_filter=query_filter,
                with_payload=with_payload,
                limit=limit
            )
        ).points

        for point in search_result:
            print(point.id, point.score, point.payload)


if __name__ == '__main__':
    # 1. 保证集合存在
    client = QdrantClient(
        host='localhost',
        port=6333,
        collection_name="test_collection"
    )
    asyncio.run(client.ensure_collection())

    # 2. 插入数据
    # points_list = [
    #     PointStruct(
    #         id=1,
    #         vector=[0.05, 0.61, 0.76, 0.74],
    #         payload={"city": "Berlin"},
    #     ),
    #     PointStruct(
    #         id=2,
    #         vector=[0.19, 0.81, 0.75, 0.11],
    #         payload={"city": "London"},
    #     ),
    #     PointStruct(
    #         id=3,
    #         vector=[0.36, 0.55, 0.47, 0.94],
    #         payload={"city": "Moscow"},
    #     ),
    #     PointStruct(
    #         id=4,
    #         vector=[0.18, 0.01, 0.85, 0.80],
    #         payload={"city": "New York"},
    #     ),
    #     PointStruct(
    #         id=5,
    #         vector=[0.24, 0.18, 0.22, 0.44],
    #         payload={"city": "Beijing"},
    #     ),
    #     PointStruct(
    #         id=6,
    #         vector=[0.35, 0.08, 0.11, 0.44],
    #         payload={"city": "Mumbai"},
    #     ),
    # ]
    # asyncio.run(client.upsert(points_list))
    query = [0.2, 0.1, 0.9, 0.7]
    # ↓ 对payload进行过滤
    query_filter = Filter(
        must=[
            FieldCondition(
                key="city",
                match=MatchValue(value='Berlin')
            )
        ]
    )

    # 3. 查询数据(无条件)
    # asyncio.run(client.search(query))
    # 查询数据(有条件)
    asyncio.run(client.search(query, query_filter=query_filter))
