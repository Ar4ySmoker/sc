"""Seed demo data for Unisphere.

Idempotent: checks by natural keys (username, community name, title, etc.)
before inserting, so it is safe to run multiple times.

Run from the backend directory:
    python seed.py
"""
import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.models import (
    User,
    Community,
    CommunityMember,
    Post,
    Comment,
    Message,
)
from app.core.security import hash_password

DEMO_PASSWORD = "student123"

USERS = [
    ("teacher", "teacher@unisphere.dev", "Преподаватель курса"),
    ("alice", "alice@unisphere.dev", "Люблю Python и котиков"),
    ("bob", "bob@unisphere.dev", "Фронтендер, делаю красиво"),
    ("carol", "carol@unisphere.dev", "Изучаю базы данных"),
]

COMMUNITIES = [
    ("general", "Общие темы и новости"),
    ("programming", "Всё о коде: Python, JS, SQL"),
    ("memes", "Мемы и смешные картинки"),
]


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        # --- users ---
        users: dict[str, User] = {}
        for username, email, bio in USERS:
            existing = (
                await db.execute(select(User).where(User.username == username))
            ).scalar_one_or_none()
            if existing:
                users[username] = existing
            else:
                user = User(
                    username=username,
                    email=email,
                    password_hash=hash_password(DEMO_PASSWORD),
                    bio=bio,
                )
                db.add(user)
                await db.flush()
                users[username] = user

        # --- communities ---
        communities: dict[str, Community] = {}
        for name, description in COMMUNITIES:
            existing = (
                await db.execute(select(Community).where(Community.name == name))
            ).scalar_one_or_none()
            if existing:
                communities[name] = existing
            else:
                community = Community(
                    name=name,
                    description=description,
                    created_by=users["teacher"].id,
                )
                db.add(community)
                await db.flush()
                communities[name] = community

        await db.commit()

        # --- memberships ---
        for username in USERS:
            uname = username[0]
            for cname, _ in COMMUNITIES:
                existing = (
                    await db.execute(
                        select(CommunityMember).where(
                            CommunityMember.community_id == communities[cname].id,
                            CommunityMember.user_id == users[uname].id,
                        )
                    )
                ).scalar_one_or_none()
                if not existing:
                    db.add(
                        CommunityMember(
                            community_id=communities[cname].id,
                            user_id=users[uname].id,
                            role="admin" if uname == "teacher" else "member",
                        )
                    )
        await db.commit()

        # --- posts (title + author is the natural key) ---
        posts_data = [
            ("programming", "alice", "Как развернуть FastAPI на сервере", "Пошаговый разбор: systemd, uvicorn, PostgreSQL и миграции Alembic.", 12, 1),
            ("programming", "bob", "Почему я выбрал React + TypeScript", "Строгая типизация ловит ошибки до продакшена. Делюсь опытом.", 8, 2),
            ("programming", "carol", "SQL JOIN за 5 минут", "INNER, LEFT, RIGHT — с примерами на нашей базе Unisphere.", 15, 0),
            ("general", "teacher", "Добро пожаловать в Unisphere!", "Это учебная соцсеть. Регистрируйтесь, создавайте сообщества и посты.", 20, 1),
            ("general", "alice", "График занятий на этой неделе", "Пн — бэкенд, Ср — фронтенд, Пт — общая сборка проекта.", 5, 0),
            ("memes", "bob", "Когда миграция прошла с первого раза", "Такое бывает редко, но метко.", 40, 3),
            ("memes", "carol", "Async/await в жизни", "Жду ответа от БД, как будто оно придёт быстрее.", 25, 1),
        ]
        posts: dict[str, Post] = {}
        for cname, author, title, content, up, down in posts_data:
            key = f"{author}:{title}"
            existing = (
                await db.execute(
                    select(Post).where(
                        Post.author_id == users[author].id,
                        Post.title == title,
                    )
                )
            ).scalar_one_or_none()
            if existing:
                posts[key] = existing
            else:
                post = Post(
                    community_id=communities[cname].id,
                    author_id=users[author].id,
                    title=title,
                    content=content,
                    upvotes=up,
                    downvotes=down,
                )
                db.add(post)
                await db.flush()
                posts[key] = post
        await db.commit()

        # --- comments (some nested) ---
        comments_data = [
            ("alice:Как развернуть FastAPI на сервере", "bob", "А uvicorn обязательно через systemd?"),
            ("alice:Как развернуть FastAPI на сервере", "carol", "Отличная шпаргалка, спасибо!"),
            ("carol:SQL JOIN за 5 минут", "alice", "Наконец-то понял разницу LEFT и INNER."),
            ("teacher:Добро пожаловать в Unisphere!", "bob", "Уже зарегистрировался, всё работает!"),
            ("bob:Когда миграция прошла с первого раза", "carol", "Не верю, что так бывает."),
        ]
        top_comments: dict[str, Comment] = {}
        for post_key, author, content in comments_data:
            existing = (
                await db.execute(
                    select(Comment).where(
                        Comment.post_id == posts[post_key].id,
                        Comment.author_id == users[author].id,
                        Comment.content == content,
                    )
                )
            ).scalar_one_or_none()
            if not existing:
                comment = Comment(
                    post_id=posts[post_key].id,
                    author_id=users[author].id,
                    content=content,
                )
                db.add(comment)
                await db.flush()
                top_comments[(post_key, author, content)] = comment
        await db.commit()

        # nested reply
        parent = top_comments.get(("alice:Как развернуть FastAPI на сервере", "bob", "А uvicorn обязательно через systemd?"))
        if parent:
            reply_content = "Да, так он перезапускается сам после падения."
            existing = (
                await db.execute(
                    select(Comment).where(
                        Comment.parent_id == parent.id,
                        Comment.content == reply_content,
                    )
                )
            ).scalar_one_or_none()
            if not existing:
                db.add(
                    Comment(
                        post_id=parent.post_id,
                        author_id=users["alice"].id,
                        parent_id=parent.id,
                        content=reply_content,
                    )
                )
                await db.commit()

        # --- messages ---
        messages_data = [
            ("alice", "bob", "Привет! Готов к пятничной сборке?"),
            ("bob", "alice", "Да, почти. Скинь, что нужно доработать."),
        ]
        for sender, receiver, content in messages_data:
            existing = (
                await db.execute(
                    select(Message).where(
                        Message.sender_id == users[sender].id,
                        Message.receiver_id == users[receiver].id,
                        Message.content == content,
                    )
                )
            ).scalar_one_or_none()
            if not existing:
                db.add(
                    Message(
                        sender_id=users[sender].id,
                        receiver_id=users[receiver].id,
                        content=content,
                    )
                )
        await db.commit()

        print("Seed done. Demo users:", ", ".join(u[0] for u in USERS))
        print(f"Login password for all demo users: {DEMO_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(seed())
