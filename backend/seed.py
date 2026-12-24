from .access import online, demo_enabled, configure_admin
from .db import engine, query, one, rows, schema, now, timedelta
from argon2 import PasswordHasher
import os

hasher = PasswordHasher()
films = [
    (
        "Горизонт событий",
        "Фантастика",
        148,
        12,
        "На краю Солнечной системы экипаж исследовательского корабля получает сигнал с Земли. Он отправлен на сто лет вперёд.",
    ),
    (
        "Неоновая ночь",
        "Триллер",
        116,
        16,
        "До рассвета у детектива есть три часа, чтобы найти свидетеля, оставившего послание на рекламных экранах Токио.",
    ),
    (
        "Лисёнок Тико",
        "Мультфильм",
        89,
        6,
        "Маленький лис отправляется за реку, чтобы вернуть весну в родной лес. Дорогу ему показывает говорящий светлячок.",
    ),
    (
        "Апрель в Париже",
        "Мелодрама",
        105,
        12,
        "Два незнакомца меняются билетами на поезд и получают один день, чтобы разыскать друг друга в Париже.",
    ),
    (
        "Последний круг",
        "Спорт",
        128,
        12,
        "После долгого перерыва гонщик возвращается в команду. Теперь его главный соперник — младший брат.",
    ),
    (
        "Белая тишина",
        "Триллер",
        113,
        16,
        "С вершины поступает сигнал бедствия. Спасатель узнаёт голос напарника, пропавшего пять лет назад.",
    ),
    (
        "Дочь степи",
        "Драма",
        142,
        12,
        "Чтобы вернуть караваны в долину, наследница престола отправляется в путь через земли враждующих племён.",
    ),
    (
        "Орби",
        "Мультфильм",
        91,
        0,
        "Списанный робот случайно запускает старую ракету и отправляется на поиски своей первой хозяйки.",
    ),
    (
        "Первая скрипка",
        "Драма",
        118,
        12,
        "Перед премьерой скрипачка находит в партитуре письмо, которое меняет её представление о семье.",
    ),
    (
        "Час теней",
        "Триллер",
        110,
        18,
        "Каждую ночь ровно на минуту в городе гаснет свет. Частный сыщик решает проследить за фонарщиком.",
    ),
    (
        "Голос океана",
        "Приключения",
        100,
        6,
        "Биолог следует за одиноким китом к подводной пещере, которой нет ни на одной карте.",
    ),
    (
        "Северный ветер",
        "Фэнтези",
        135,
        12,
        "Хранительница перевала заключает союз с последним драконом, чтобы спасти город от вечной зимы.",
    ),
]


def init():
    with engine.begin() as db:
        db.exec_driver_sql("BEGIN IMMEDIATE")
        for statement in schema.split(";"):
            db.exec_driver_sql(statement)
        if not one(db, "select id from movies"):
            for i, f in enumerate(films):
                db.exec_driver_sql(
                    "insert into movies(title,genre,duration,age,description,year,poster,soon) values(?,?,?,?,?,?,?,?)",
                    (*f, 2026, i, int(i >= 10)),
                )
            for h in [
                ("Standard", 8, 10),
                ("VIP", 4, 5),
                ("IMAX", 10, 12),
                ("Comfort", 6, 8),
            ]:
                db.exec_driver_sql("insert into halls(name,rows,cols) values(?,?,?)", h)
        if online():
            configure_admin(db, hasher)
        elif demo_enabled():
            for role, admin in [("demo", 0), ("admin", 1)]:
                email = role + "@lumi.kz"
                if not one(db, "select id from users where email=:e", e=email):
                    query(
                        db,
                        "insert into users(name,email,password,admin) values(:n,:e,:p,:a)",
                        n="Администратор" if admin else "Зритель",
                        e=email,
                        p=hasher.hash(
                            os.getenv(
                                "LUMI_" + role.upper() + "_PASSWORD", "Cinema26" + role
                            )
                        ),
                        a=admin,
                    )
        movies = rows(
            db,
            "select id from movies where archived=0 and soon=0 and duration<=165 order by id",
        )
        for offset in range(8):
            day = (now().date() + timedelta(days=offset)).isoformat()
            if (
                not movies
                or not query(
                    db, "insert or ignore into seeded values(:day)", day=day
                ).rowcount
            ):
                continue
            for i in range(20):
                h = i % 4
                start = f"{day}T{10+i//4*3:02}:{h*10:02}"
                if (
                    not one(
                        db,
                        "select id from sessions where hall=:h and substr(start,1,10)=:d",
                        h=h + 1,
                        d=day,
                    )
                    or i >= 4
                ):
                    from .service import conflict

                    m = movies[(i + offset * 3) % len(movies)]["id"]
                    if not conflict(db, m, h + 1, start):
                        query(
                            db,
                            "insert into sessions(movie,hall,start,price) values(:m,:h,:s,:p)",
                            m=m,
                            h=h + 1,
                            s=start,
                            p=[1800, 4500, 3200, 2400][h] + 500 * (i >= 12),
                        )
