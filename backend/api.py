from .access import online, demo_enabled
import secrets, os
from datetime import datetime
from contextlib import asynccontextmanager
from pathlib import Path
from argon2.exceptions import VerifyMismatchError
from fastapi import FastAPI, Depends, Request, Response, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictInt
from sqlalchemy.exc import IntegrityError
from .db import transaction, query, rows, one, now, timedelta, engine
from .seed import init, hasher
from . import service as svc
from .service import require


@asynccontextmanager
async def lifespan(app):
    import asyncio
    from contextlib import suppress

    async def refresh_days():
        while True:
            await asyncio.sleep(3600)
            await asyncio.to_thread(init)

    init()
    task = asyncio.create_task(refresh_days())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        engine.dispose()


app = FastAPI(title="LUMI Cinema", lifespan=lifespan)
DB = Depends(transaction, scope="function")


@app.exception_handler(ValueError)
async def invalid(_, err):
    return JSONResponse({"detail": str(err)}, 409)


@app.exception_handler(IntegrityError)
async def collision(_, err):
    return JSONResponse({"detail": "Данные уже заняты"}, 409)


@app.exception_handler(RequestValidationError)
async def validation(_, err):
    return JSONResponse(
        {"detail": "Проверьте поля формы, адрес почты и формат данных"}, 422
    )


def me(request: Request, db=DB):
    return one(
        db,
        "select id,name,email,admin from users join tokens on uid=id where token=:t and expires>:x",
        t=request.cookies.get("session"),
        x=now().isoformat(),
    )


def user(u=Depends(me)):
    return require(u, "Войдите в аккаунт", 401)


def admin(u=Depends(user)):
    require(u["admin"], "Нет доступа", 403)
    return u


U = Depends(user)
A = Depends(admin)


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Credentials(Input):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class Profile(Credentials):
    name: str = Field(min_length=1, max_length=60, pattern=r"\S")


class PasswordCheck(Input):
    password: str = Field(min_length=8, max_length=128)


class Reset(Credentials):
    code: str = Field(min_length=16, max_length=80)


def issue_key(db, uid):
    import hashlib
    code = secrets.token_hex(16)
    digest = hashlib.sha256(code.encode()).hexdigest()
    query(db, "insert or replace into recovery(uid,digest) values(:u,:d)", u=uid, d=digest)
    return "-".join(code[i:i+8] for i in range(0, 32, 8))


@app.post("/api/recovery-key")
def recovery_key(data: PasswordCheck, response: Response, u=U, db=DB):
    require(not u["admin"], "Пароль администратора задаётся в Railway", 403)
    row = one(db, "select password from users where id=:u", u=u["id"])
    try:
        hasher.verify(row["password"], data.password)
    except VerifyMismatchError:
        raise HTTPException(403, "Введите текущий пароль")
    response.headers["Cache-Control"] = "no-store"
    return {"recovery": issue_key(db, u["id"])}


@app.post("/api/reset")
def reset(data: Reset, response: Response, db=DB):
    import hashlib
    code = data.code.strip().lower().replace("-", "")
    digest = hashlib.sha256(code.encode()).hexdigest()
    row = require(one(db, """select uid from recovery join users on users.id=uid
        where email=:email and digest=:digest and admin=0""",
        email=data.email.lower(), digest=digest), "Проверьте почту и резервный код", 400)
    uid = row["uid"]
    query(db, "update users set password=:p where id=:u", p=hasher.hash(data.password), u=uid)
    query(db, "delete from tokens where uid=:u", u=uid)
    response.headers["Cache-Control"] = "no-store"
    return {"recovery": issue_key(db, uid)}


@app.post("/api/register", status_code=201)
def register(p: Profile, response: Response, db=DB):
    require(
        p.email.lower() not in {"admin@lumi.kz", "demo@lumi.kz"},
        "Адрес зарезервирован",
        409,
    )
    query(
        db,
        "insert into users(name,email,password) values(:n,:e,:p)",
        n=p.name.strip(),
        e=p.email.lower(),
        p=hasher.hash(p.password),
    )
    account = login(p, response, db)
    response.headers["Cache-Control"] = "no-store"
    return {**account, "recovery": issue_key(db, account["id"])}


@app.post("/api/login")
def login(p: Credentials, response: Response, db=DB):
    u = require(
        one(db, "select * from users where email=:e", e=p.email.lower()),
        "Неверная почта или пароль",
        401,
    )
    try:
        hasher.verify(u.pop("password"), p.password)
    except VerifyMismatchError:
        raise HTTPException(401, "Неверная почта или пароль")
    token = secrets.token_urlsafe(36)
    query(
        db,
        "insert into tokens values(:t,:id,:x)",
        t=token,
        id=u["id"],
        x=(now() + timedelta(days=7)).isoformat(),
    )
    response.set_cookie(
        "session",
        token,
        max_age=604800,
        httponly=True,
        samesite="strict",
        secure=online(),
    )
    return u


@app.post("/api/logout")
def logout(request: Request, response: Response, db=DB):
    query(db, "delete from tokens where token=:t", t=request.cookies.get("session"))
    response.delete_cookie("session")
    return True


@app.get("/api/movies")
def movies(db=DB):
    data = rows(
        db,
        """select m.*, (select count(*) from booking_seats bs join sessions s on s.id=bs.sid where bs.active=1 and s.movie=m.id) sold from movies m where archived=0 order by id""",
    )
    for m in data:
        m["length"] = svc.film(m).get_duration("ru")
    return data


@app.get("/api/movies/{id}")
def movie(id: int, db=DB):
    return require(next((m for m in movies(db) if m["id"] == id), None))


@app.get("/api/halls")
def halls(db=DB):
    return rows(db, "select * from halls")


@app.get("/api/sessions")
def sessions(db=DB):
    return svc.shows(db, "start>:t and m.archived=0", t=now().isoformat())


@app.get("/api/home")
def home(db=DB, u=Depends(me)):
    return dict(
        user=u,
        demo=demo_enabled() and not os.getenv("LUMI_DEMO_PASSWORD"),
        movies=movies(db),
        sessions=sessions(db),
        halls=halls(db),
        days=[(now().date() + timedelta(days=i)).isoformat() for i in range(8)],
    )


@app.get("/api/sessions/{id}")
def layout(id: int, db=DB):
    s = svc.domain(db, id)
    return dict(
        map=s.hall.get_hall_map(),
        taken=sorted(s.booked),
        free=len(s.available_seats()),
        available=s.available_seats(),
        price=s.price,
    )


class Choice(Input):
    sid: StrictInt
    seats: list[StrictInt] = Field(max_length=120)


@app.post("/api/quote")
def quote(p: Choice, db=DB):
    return {"total": svc.quote(db, p.sid, p.seats).total}


@app.post("/api/bookings", status_code=201)
def book(p: Choice, db=DB, u=U):
    return svc.create(db, u, p.sid, p.seats)


@app.get("/api/bookings")
def history(db=DB, u=U):
    return svc.tickets(db, u)


@app.get("/api/bookings/{id}")
def ticket(id: str, db=DB, u=U):
    result = require(svc.tickets(db, u, id))[0]
    require(result["status"] != "pending", "Заказ ещё не подтверждён", 409)
    return result


@app.post("/api/bookings/{id}/confirm")
def confirm(id: str, db=DB, u=U):
    return svc.change(db, u, id)


@app.post("/api/bookings/{id}/cancel")
def cancel(id: str, db=DB, u=U):
    return svc.change(db, u, id, True)


class Film(Input):
    title: str = Field(pattern=r"\S", max_length=80)
    genre: str = Field(pattern=r"\S", max_length=40)
    age: int = Field(ge=0, le=21)
    year: int = Field(ge=1895, le=2100)
    duration: int = Field(ge=1, le=480)
    description: str = Field(pattern=r"\S", max_length=1500)
    poster: int = Field(ge=0, le=11)
    soon: bool = False


@app.post("/api/admin/movies")
def add_movie(p: Film, db=DB, u=A):
    query(
        db,
        "insert into movies(title,genre,age,year,duration,description,poster,soon) values(:title,:genre,:age,:year,:duration,:description,:poster,:soon)",
        **p.model_dump(),
    )
    return True


@app.put("/api/admin/movies/{id}")
def edit_movie(id: int, p: Film, db=DB, u=A):
    for s in svc.shows(db, "s.movie=:id", id=id):
        require(
            not p.soon
            and not svc.conflict(db, id, s["hall"], s["start"], s["id"], p.duration),
            "Конфликт с расписанием",
            409,
        )
    require(
        query(
            db,
            "update movies set title=:title,genre=:genre,age=:age,year=:year,duration=:duration,description=:description,poster=:poster,soon=:soon where id=:id",
            id=id,
            **p.model_dump(),
        ).rowcount
    )
    return True


@app.delete("/api/admin/movies/{id}")
def archive(id: int, db=DB, u=A):
    require(
        not one(
            db,
            "select b.id from bookings b join sessions s on b.sid=s.id where s.movie=:id and b.status='confirmed' and start>:t",
            id=id,
            t=now().isoformat(),
        ),
        "Есть действующие билеты",
        409,
    )
    require(query(db, "update movies set archived=1 where id=:id", id=id).rowcount)
    return True


class Show(Input):
    movie: int
    hall: int
    start: datetime
    price: int = Field(gt=0, le=1000000)


def save(db, p, id=None):
    require(
        p.start.tzinfo is None and p.start.replace(second=0, microsecond=0) > now(),
        "Укажите будущее время Астаны",
        422,
    )
    start = p.start.isoformat(timespec="minutes")
    require(
        one(
            db, "select id from movies where id=:m and archived=0 and soon=0", m=p.movie
        )
    )
    require(one(db, "select id from halls where id=:h", h=p.hall))
    require(
        not svc.conflict(db, p.movie, p.hall, start, id or 0),
        "Зал занят. Нужен перерыв 15 минут.",
        409,
    )
    if id is not None:
        require(
            not one(
                db, "select id from bookings where sid=:id and status!='pending'", id=id
            ),
            "Есть история заказов",
            409,
        )
        require(
            query(
                db,
                "update sessions set movie=:movie,hall=:hall,start=:start,price=:price where id=:id and start>:t",
                id=id,
                t=now().isoformat(),
                **(p.model_dump() | dict(start=start)),
            ).rowcount
        )
        query(db, "update bookings set status='cancelled' where sid=:id", id=id)
    else:
        query(
            db,
            "insert into sessions(movie,hall,start,price) values(:movie,:hall,:start,:price)",
            **(p.model_dump() | dict(start=start)),
        )
    return True


@app.post("/api/admin/sessions")
def add_show(p: Show, db=DB, u=A):
    return save(db, p)


@app.put("/api/admin/sessions/{id}")
def edit_show(id: int, p: Show, db=DB, u=A):
    return save(db, p, id)


@app.get("/api/admin/stats")
def stats(db=DB, u=A):
    ss = sessions(db)
    orders = svc.tickets(db, u, admin=True)
    films = {m["id"]: svc.film(m) for m in movies(db)}
    occupied = {}
    for order in orders:
        if order["status"] == "confirmed" and not order["past"]:
            occupied.setdefault(order["sid"], []).extend(order["seats"])
    shows = [
        svc.restore_session(s, films[s["movie"]], occupied.get(s["id"], [])) for s in ss
    ]
    return {
        "orders": orders,
        "metrics": {
            "Фильмов": len(films),
            "Сеансов": len(ss),
            "Заказов за всё время": len(orders),
            "Мест занято": sum(len(s.booked) for s in shows),
            "Сумма, ₸": sum(s.revenue() for s in shows),
            "Заполнение, %": round(
                sum(s.occupancy() for s in shows) / max(len(ss), 1),
                1,
            ),
        },
    }


dist = Path(__file__).resolve().parents[1] / "web" / "dist"
if dist.exists():
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404)
        if "/" not in path and (dist / path).is_file():
            return FileResponse(dist / path)
        return FileResponse(dist / "index.html")

