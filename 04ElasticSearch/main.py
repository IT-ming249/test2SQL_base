import asyncio
from elasticsearch import AsyncElasticsearch, helpers

"""
1. 索引（Index）
索引可以理解为一类文档的集合，作用有些类似于关系型数据库中的“表”。例如，student_index 就表示一个用于存储学生信息的索引。
2. 文档（Document）
文档是 Elasticsearch 中最基本的数据单位，通常使用 JSON 结构表示。一条学生信息、一条日志记录、一条商品数据，都可以看成一个文档。
3. 字段（Field）
字段就是文档中的具体属性，例如 name、age、city、score 都是字段。字段相当于 JSON 对象中的键。
4. 映射（Mapping）
映射用于定义字段的数据类型以及字段如何被索引。例如某个字段是 text、keyword、integer 还是 float，都由映射决定。

感觉有点像mongoDB
"""


async def test_connection():
    client = AsyncElasticsearch("http://localhost:9200")
    
    try:
        info = await client.info()
        print("连接成功")
        print(info["version"]["number"])
    finally:
        await client.close()

async def ensure_index():
    client = AsyncElasticsearch("http://localhost:9200")

    try:
        mappings = {
        "properties": {
            "name": {"type": "text"},
            "age": {"type": "integer"},
            "city": {"type": "keyword"},
            "score": {"type": "float"}
            }
        }
        exists = await client.indices.exists(index="student_index")
        if not exists:
            resp = await client.indices.create(
                index="student_index",
                mappings=mappings
            )
            print(resp)
    finally:
        await client.close()

async def insert_document():
    client = AsyncElasticsearch("http://localhost:9200")

    document = {
        "name": "张三",
        "age": 20,
        "city": "Shanghai",
        "score": 95.5
    }
    try:
        resp = await client.index(
            index="student_index",
            id="1",
            document=document
        )
        print(resp["result"])
        # 写入后的数据不会立刻被搜索到，如果需要立即生效，可以手动刷新索引
        await client.indices.refresh(index="student_index")
        print("索引已刷新")
    finally:
        await client.close()

async def query_document(id: str = None, query:dict = None):
    client = AsyncElasticsearch("http://localhost:9200")

    try:
        if id:
            # 根据id获取文档
            resp = await client.get(index="student_index", id="1")
            print("根据获取文档:", resp["_source"])
        elif query:
            # 根据查询条件获取文档
            resp = await client.search(
                index="student_index",
                query=query,
            )

            for hit in resp["hits"]["hits"]:
                print("根据查询条件获取文档：", hit["_source"])

        # 获取全部文档
        resp = await client.search(
                        index="student_index",
                        query={"match_all": {}},
                    )
        
        print("命中文档数：", resp["hits"]["total"]["value"])
        for hit in resp["hits"]["hits"]:
            print(hit["_source"])

    finally:
        await client.close()

async def update_document():
    client = AsyncElasticsearch("http://localhost:9200")

    try:
        resp = await client.update(
            index="student_index",
            id="1",
            doc={
            "city": "Beijing",
            "score": 98
            }
        )
        print(resp["result"])
    finally:
        await client.close()

async def delete_document():
    client = AsyncElasticsearch("http://localhost:9200")

    try:
        resp = await client.delete(index="student_index", id="1")
        print(resp["result"])
    finally:
        await client.close()

async def delete_index():
    client = AsyncElasticsearch("http://localhost:9200")

    try:
        resp = await client.indices.delete(index="student_index")
        print(resp)
    finally:
        await client.close()

async def generate_docs():
    for i in range(1, 6):
        yield {
            "_index": "student_index",
            "_id": str(i),
            "_source": {
                "name": f"学生{i}",
                "age": 18 + i,
                "city": "Shanghai",
                "score": 80 + i
            }
        }


async def bluk_insert():
    client = AsyncElasticsearch("http://localhost:9200")

    mappings = {
        "properties": {
            "name": {"type": "text"},
            "age": {"type": "integer"},
            "city": {"type": "keyword"},
            "score": {"type": "float"}
        }
    }

    try:
        exists = await client.indices.exists(index="student_index")
        if not exists:
            await client.indices.create(index="student_index", mappings=mappings)

        success, failed = await helpers.async_bulk(client, generate_docs())
        print("成功写入数量：", success)
        print("失败数量：", len(failed) if isinstance(failed, list) else failed)

        await client.indices.refresh(index="student_index")

        resp = await client.search(
            index="student_index",
            query={"match_all": {}}
        )

        for hit in resp["hits"]["hits"]:
            print(hit["_id"], hit["_source"])
    finally:
        await client.close()

if __name__ == "__main__":
    # 基操
    # asyncio.run(test_connection())
    # 创
    # asyncio.run(ensure_index())
    # 增
    # asyncio.run(insert_document())
    # 查
    query = {"match":{"name": "张三"}}
    # asyncio.run(query_document(id="1"))
    # asyncio.run(query_document(query=query))
    # asyncio.run(query_document())
    # 改
    # asyncio.run(update_document())
    # asyncio.run(query_document(id="1"))
    # 删
    # asyncio.run(delete_document())
    # asyncio.run(delete_index())

    # 批量插入
    asyncio.run(bluk_insert())