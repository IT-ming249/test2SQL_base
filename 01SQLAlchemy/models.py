from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text, ForeignKey


# 定义命名约定的Base类
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        # ix: index，索引。
        "ix": 'ix_%(column_0_label)s',
        # un：unique，唯一约束
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        # ck：Check，检查约束
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        # fk：Foreign Key，外键约束
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        # pk：Primary Key，主键约束
        "pk": "pk_%(table_name)s"
    })


class User(Base):
    __tablename__ = 'user'
    # 左侧python层面的类型定义，右侧是数据库层面的类型定义
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(100))
    password: Mapped[str] = mapped_column(String(200))

    # 与user_extension反向引用，back_populates名称要与UserExtension定义的相同
    user_extension: Mapped["UserExtension"] = relationship(back_populates="user", uselist=False, lazy="immediate")
    articles: Mapped[list['Article']] = relationship(back_populates="author")


# 和User模型一对一关系
class UserExtension(Base):
    __tablename__ = 'user_extension'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    university: Mapped[str] = mapped_column(String(100))
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"))
    # 与user的反向引用，自动寻找外键对应的表，将对应表的orm赋值给当前字段
    user: Mapped["User"] = relationship(back_populates="user_extension")


# 和Article是多对多关系
class Tag(Base):
    __tablename__ = 'tag'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    # secondary传中间表的名称
    articles: Mapped[list["Article"]] = relationship(secondary="article_tag", back_populates='tags', lazy='dynamic')


# 和User是一对多关系
class Article(Base):
    __tablename__ = 'article'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(100))
    content: Mapped[str] = mapped_column(Text)
    author_id: Mapped[int] = mapped_column(Integer, ForeignKey('user.id'))
    author: Mapped["User"] = relationship(back_populates='articles')
    tags: Mapped[list["Tag"]] = relationship(secondary="article_tag", back_populates='articles', lazy='dynamic')


# Article和Tag多对多关系的中间表
class ArticleTag(Base):
    __tablename__ = "article_tag"
    article_id: Mapped[int] = mapped_column(Integer, ForeignKey("article.id"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(Integer, ForeignKey("tag.id"), primary_key=True)
