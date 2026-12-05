import asyncio
from sqlalchemy import select

from models import User, UserExtension, Article, Tag
from exts import engine, AsyncSessionFactory


async def insert_data():
    try:
        async with AsyncSessionFactory() as session:
            # 开启一个事务
            async with session.begin():
                # 用户
                user1 = User(email="john@gmail.com", password="pwd1", username="john")
                user2 = User(email="mason@gmail.com", password="pwd2", username="mason")

                # 用户拓展信息
                user_extension1 = UserExtension(university="Tsinghua", user=user1)
                user_extension2 = UserExtension(university="BeiBig", user=user2)

                # 文章信息
                article1 = Article(title="java", content="This is a java teaching", author=user1)
                article2 = Article(title="python", content="This is a python teaching", author=user2)

                # 标签信息
                tag1 = Tag(name="coding", articles=[article1, article2])

                session.add_all([user1, user2, user_extension1, user_extension2, tag1, article1, article2])
    except Exception as e:
        print(e)
        raise
    finally:
        # 事务执行完毕以后要关闭数据库连接
        await engine.dispose()
    print("数据添加成功")


async def query_data():
    try:
        async with AsyncSessionFactory() as session:
            result = await session.execute(
                select(User).where(User.email == "john@gmail.com")
            )
            user = result.scalar_one_or_none()
            if user:
                print(f"Found user: {user.username}")
            else:
                print("User not found")
    finally:
        # Close aiomysql pool before asyncio loop exits.
        await engine.dispose()


async def update_data():
    try:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                result = await session.execute(
                    select(User).where(User.email == "john@gmail.com")
                )
                user = result.scalar_one_or_none()
                if user:
                    user.username = "jimmy"
        print("Data updated successfully")
    finally:
        # Close aiomysql pool before asyncio loop exits.
        await engine.dispose()


async def delete_data():
    try:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                result = await session.execute(
                    select(Article).where(Article.title.contains("java"))
                )
                articles = result.scalars().all()
                for article in articles:
                    await session.delete(article)
        print("Data deleted successfully")
    finally:
        # Close aiomysql pool before asyncio loop exits.
        await engine.dispose()


async def main():
    # await insert_data()
    await query_data()

    # await update_data()
    # await query_data()

    # await delete_data()


if __name__ == '__main__':
    asyncio.run(main())
