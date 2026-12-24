"""Отдельные правила для локального показа и сервера с HTTPS."""

import os
from .db import query, one


def online():
    return (
        os.getenv("LUMI_ENV") == "production"
        or bool(os.getenv("RAILWAY_ENVIRONMENT"))
        or os.getenv("LUMI_HTTPS") == "1"
    )


def demo_enabled():
    return not online() and os.getenv("LUMI_DEMO") == "1"


def configure_admin(db, hasher):
    # Не допускаем перенос базы с общими паролями в интернет.
    if one(
        db,
        "select id from users where lower(email) in ('admin@lumi.kz','demo@lumi.kz')",
    ):
        raise RuntimeError("Для хостинга нужен отдельный файл базы без демо-аккаунтов")
    password = os.getenv("LUMI_ADMIN_PASSWORD")
    email = os.getenv("LUMI_ADMIN_EMAIL", "").strip().lower()
    if not email and not password:
        return
    if not email or "@" not in email or not password or len(password) < 16:
        raise RuntimeError("Задайте LUMI_ADMIN_EMAIL и случайный пароль от 16 символов")
    u = one(db, "select * from users where email=:e", e=email)
    if not u:
        query(
            db,
            "insert into users(name,email,password,admin) values('Администратор',:e,:p,1)",
            e=email,
            p=hasher.hash(password),
        )
    elif not u["admin"]:
        raise RuntimeError("Адрес занят обычным пользователем")
    else:
        from argon2.exceptions import VerifyMismatchError

        try:
            hasher.verify(u["password"], password)
        except VerifyMismatchError:
            query(
                db,
                "update users set password=:p where id=:i",
                p=hasher.hash(password),
                i=u["id"],
            )
            query(db, "delete from tokens where uid=:i", i=u["id"])
