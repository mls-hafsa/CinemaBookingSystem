from uuid import uuid4
from fastapi import HTTPException
from .db import now, query, one, rows
from models.movie import Movie
from models.cinema_hall import CinemaHall
from models.session import Session
from models.booking import Booking


def require(condition, message="Запись не найдена", code=404):
    if not condition:
        raise HTTPException(code, message)
    return condition


def film(m):
    return Movie(m["title"], m["genre"], m["duration"], m["age"], m["description"])


def conflict(db, movie, hall, start, exclude=0, duration=None):
    length = (
        duration
        or require(one(db, "select duration from movies where id=:m", m=movie))[
            "duration"
        ]
    )
    return one(
        db,
        """select s.id from sessions s join movies m on s.movie=m.id
 where s.hall=:h and s.id!=:id and datetime(s.start,'+'||(m.duration+15)||' minutes')>datetime(:start)
 and datetime(s.start)<datetime(:start,'+'||(:length+15)||' minutes')""",
        h=hall,
        id=exclude,
        start=start,
        length=length,
    )


def shows(db, where="1", **params):
    data = rows(
        db,
        f"""select s.*,h.name,h.rows,h.cols,m.archived,
 h.rows*h.cols-(select count(*) from booking_seats where sid=s.id and active=1) free
 from sessions s join halls h on h.id=s.hall join movies m on s.movie=m.id
 where {where} order by start""",
        **params,
    )
    for s in data:
        s["format"] = "IMAX" if s["name"] == "IMAX" else "2D"
    return data


def domain(db, sid, price=None):
    data = require(shows(db, "s.id=:sid", sid=sid))[0]
    require(data["start"] > now().isoformat(), "Сеанс уже начался", 409)
    require(not data["archived"] or price, "Фильм в архиве", 409)
    movie = film(one(db, "select * from movies where id=:id", id=data["movie"]))
    taken = query(
        db, "select seat from booking_seats where active=1 and sid=:id", id=sid
    ).scalars()
    return restore_session(data, movie, taken, price)


def restore_session(data, movie, taken, price=None):
    """Одно состояние сеанса на время текущего запроса."""
    hall = CinemaHall(data["name"], data["rows"], data["cols"])
    session = Session(movie, hall, *data["start"].split("T"), price or data["price"])
    session.booked.update(taken)
    return session


def quote(db, sid, seats):
    b = Booking(uuid4().hex, domain(db, sid), seats)
    b.validate_seats()
    return b


def create(db, user, sid, seats):
    b = quote(db, sid, seats)
    query(
        db,
        "insert into bookings values(:id,:uid,:sid,:price,'pending',:created)",
        id=b.booking_id,
        uid=user["id"],
        sid=sid,
        price=b.session.price,
        created=now().isoformat(),
    )
    for n in seats:
        query(
            db,
            "insert into booking_seats(bid,sid,seat) values(:id,:sid,:n)",
            id=b.booking_id,
            sid=sid,
            n=n,
        )
    return {"id": b.booking_id, "total": b.total}


def tickets(db, user, bid=None, admin=False):
    result = rows(
        db,
        """select b.*,s.start,h.name,h.rows,h.cols,m.title,m.poster from bookings b join sessions s on s.id=b.sid join halls h on h.id=s.hall join movies m on m.id=s.movie
 where (:admin or b.uid=:uid) and ((:bid is null and b.status!='pending') or b.id=:bid) order by b.created desc""",
        admin=admin,
        uid=user["id"],
        bid=bid,
    )
    for b in result:
        b["seats"] = list(
            query(
                db,
                "select seat from booking_seats where bid=:id order by seat",
                id=b["id"],
            ).scalars()
        )
        hall = CinemaHall(b["name"], b["rows"], b["cols"])
        b["positions"] = [hall.get_seat_position(n) for n in b["seats"]]
        b["total"] = b["price"] * len(b["seats"])
        b["past"] = b["start"] <= now().isoformat()
    return result


def change(db, user, bid, cancel=False):
    t = require(tickets(db, user, bid, admin=cancel and user["admin"]))[0]
    session = domain(db, t["sid"], t["price"] if cancel else None)
    b = Booking(bid, session, t["seats"], t["status"])
    if cancel:
        b.cancel()
    else:
        require(
            session.price == t["price"], "Цена изменилась. Выберите сеанс снова", 409
        )
        b.confirm()
    query(
        db,
        "update booking_seats set active=:active where bid=:id",
        active=int(not cancel),
        id=bid,
    )
    query(db, "update bookings set status=:s where id=:id", s=b.status, id=bid)
    return {"id": bid, "status": b.status, "total": b.total}
