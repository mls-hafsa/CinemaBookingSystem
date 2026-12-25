from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from models.movie import Movie
from models.cinema_hall import CinemaHall
from models.session import Session
from models.booking import Booking
from backend import db, seed, api


@pytest.fixture
def show():
    return Session(
        Movie("Тест", "Драма", 120, 12, "Текст"),
        CinemaHall("Зал", 2, 3),
        "2026-10-10",
        "12:00",
        2000,
    )


def test_movie(show):
    m = show.movie
    assert m.get_duration() == "2 h 0 min" and m.is_allowed(12) and not m.is_allowed(11)
    m.duration = 59
    assert m.get_duration() == "0 h 59 min"
    assert m.title in m.get_info()


def test_hall(show):
    h = show.hall
    assert h.total_seats() == 6 and h.is_valid_seat(1) and h.is_valid_seat(6)
    assert h.get_hall_map() == [[1, 2, 3], [4, 5, 6]]
    assert h.get_seat_position(4) == (2, 1)
    for n in (-1, 0, 7, 1.5, True):
        assert not h.is_valid_seat(n)
        assert h.get_seat_position(n) is None


def test_session(show):
    other = Session(show.movie, show.hall, show.date, "18:00", 3000)
    show.book(1)
    assert (
        show.available_seats() == [2, 3, 4, 5, 6]
        and show.revenue() == 2000
        and show.occupancy() == pytest.approx(100 / 6)
    )
    assert other.available_seats() == [1, 2, 3, 4, 5, 6]
    assert not show.book(1)
    show.cancel(1)
    assert not show.cancel(1)
    assert not show.revenue()


@pytest.mark.parametrize(
    "seats", [[], [1, 1], [1, 7], [1, 0], [-2], [2.0], [True], ["3"], [1, 4]]
)
def test_invalid(show, seats):
    show.book(4)
    b = Booking("1", show, seats)
    assert not b.ch_selected_seats()
    with pytest.raises(ValueError):
        b.confirm()
    assert show.booked == {4} and b.status == "pending"


def test_group(show):
    b = Booking("1", show, [2, 3])
    b.validate_seats()
    assert not show.booked
    b.confirm()
    assert b.total == 4000 and show.booked == {2, 3}
    with pytest.raises(ValueError):
        b.confirm()
    show.book(1)
    b.cancel()
    assert show.booked == {1} and b.status == "cancelled"
    with pytest.raises(ValueError):
        b.cancel()


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(
        "sqlite:///" + str(tmp_path / "test.db"),
        connect_args={"check_same_thread": False},
    )
    event.listen(engine, "connect", db.foreign_keys)
    for mod in (db, seed, api):
        monkeypatch.setattr(mod, "engine", engine)
    monkeypatch.setenv("LUMI_DEMO", "1")
    monkeypatch.delenv("LUMI_ADMIN_PASSWORD", raising=False)
    with TestClient(api.app) as c:
        register(c, "one")
        yield c


def register(c, name):
    assert (
        c.post(
            "/api/register",
            json=dict(name=name, email=name + "@example.com", password="password26"),
        ).status_code
        == 201
    )


def draft(c, sid, seats):
    r = c.post("/api/bookings", json=dict(sid=sid, seats=seats))
    assert r.status_code == 201, r.text
    return "/api/bookings/" + r.json()["id"]


def test_api(client):
    c = client
    data = c.get("/api/home").json()
    assert len(data["movies"]) == 12 and len(data["days"]) == 8
    s = data["sessions"][0]
    sid = s["id"]
    for seats in ([], [0], [2, 2], [999], [True], [1.5]):
        assert c.post("/api/bookings", json=dict(sid=sid, seats=seats)).status_code in (
            409,
            422,
        )
    assert (
        c.post("/api/bookings", json=dict(sid=sid, seats=[1], price=1)).status_code
        == 422
    )
    path = draft(c, sid, [2, 3])
    assert c.post(path + "/confirm").json()["total"] == 2 * s["price"]
    assert c.post(path + "/confirm").status_code == 409
    assert c.get("/api/admin/stats").status_code == 403
    with TestClient(api.app) as other:
        register(other, "two")
        assert other.get(path).status_code == 404
        assert other.post(path + "/cancel").status_code == 404
        assert other.get("/api/bookings").json() == []
        assert len(other.get("/api/sessions").json()) == len(data["sessions"])
        assert other.get("/api/sessions/" + str(sid)).json()["taken"] == [2, 3]
    assert c.post(path + "/cancel").status_code == 200
    assert c.post(path + "/cancel").status_code == 409
    assert c.get("/api/bookings").json()[0]["status"] == "cancelled"
    assert c.post(draft(c, sid, [3]) + "/confirm").status_code == 200
    c.post("/api/logout")
    assert c.get(path).status_code == 401


def test_race(client):
    sid = client.get("/api/sessions").json()[0]["id"]
    with TestClient(api.app) as other:
        register(other, "rival")
        gate = Barrier(2)

        def run(c, n):
            url = draft(c, sid, [1, n])
            gate.wait(timeout=10)
            return c.post(url + "/confirm").status_code

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(run, [client, other], [2, 3]))
        assert sorted(results) == [200, 409]
        assert client.get("/api/sessions/" + str(sid)).json()["taken"] in (
            [1, 2],
            [1, 3],
        )


def test_admin(client):
    c = client
    assert (
        c.post(
            "/api/login", json=dict(email="admin@lumi.kz", password="Cinema26admin")
        ).status_code
        == 200
    )
    s = c.get("/api/sessions").json()[0]
    url = "/api/admin/sessions"
    p = {k: s[k] for k in ("movie", "hall", "start", "price")}
    assert c.post(url, json=p).status_code == 409
    p["start"] = (db.now() + db.timedelta(days=10)).isoformat(timespec="minutes")
    assert c.post(url, json=p).status_code == 200
    assert c.get("/api/admin/stats").status_code == 200
    url = "/api/admin/movies"
    film = dict(
        title="Тест",
        genre="Драма",
        year=2025,
        duration=91,
        age=6,
        description="Тест",
        poster=2,
    )
    assert c.post(url, json=film).status_code == 200
    assert c.put(url + "/13", json=film | {"age": 12}).status_code == 200
    assert c.get("/api/movies/13").json()["age"] == 12
    assert c.delete(url + "/13").status_code == 200
    assert c.get("/api/movies/13").status_code == 404


def test_console_compatibility(show):
    selection = [1, 2]
    booking = Booking(1, show, selection, "pending")
    assert booking.ch_selected_seats() and not show.booked
    booking.confirm()
    selection.append(4)
    show.book(4)
    show.price = 3500
    assert booking.total == 4000 and "4000" in booking.get_info()
    booking.cancel()
    assert show.booked == {4}
    assert show.movie.get_duration("ru") == "2 ч 0 мин"


def test_pending_and_positions(client):
    s = client.get("/api/sessions").json()[0]
    path = draft(client, s["id"], [1, s["cols"] + 1])
    assert client.get(path).status_code == 409
    assert client.get("/api/bookings").json() == []
    assert client.post(path + "/confirm").status_code == 200
    assert client.get(path).json()["positions"] == [[1, 1], [2, 1]]
    layout = client.get("/api/sessions/" + str(s["id"])).json()
    assert len(layout["available"]) == layout["free"] == s["free"] - 2
    assert not set(layout["available"]).intersection(layout["taken"])


def test_admin_totals_and_cancel(client):
    s = client.get("/api/sessions").json()[0]
    path = draft(client, s["id"], [1, 3])
    assert client.post(path + "/confirm").status_code == 200
    client.post(
        "/api/login", json={"email": "admin@lumi.kz", "password": "Cinema26admin"}
    )
    metrics = client.get("/api/admin/stats").json()["metrics"]
    assert metrics["Мест занято"] == 2
    assert metrics["Сумма, ₸"] == 2 * s["price"]
    assert client.post(path + "/cancel").status_code == 200
    assert client.get("/api/admin/stats").json()["metrics"]["Сумма, ₸"] == 0


def test_past_and_buffer(client):
    from datetime import datetime, timedelta

    shows = client.get("/api/sessions").json()
    movies = {m["id"]: m for m in client.get("/api/movies").json()}
    previous = {}
    for s in shows:
        start = datetime.fromisoformat(s["start"])
        assert start >= previous.get(s["hall"], datetime.min)
        previous[s["hall"]] = start + timedelta(
            minutes=movies[s["movie"]]["duration"] + 15
        )
    sid = shows[0]["id"]
    with db.engine.begin() as conn:
        db.query(
            conn, "update sessions set start='2000-01-01T10:00' where id=:id", id=sid
        )
    assert (
        client.post("/api/bookings", json={"sid": sid, "seats": [1]}).status_code == 409
    )
    assert sid not in [s["id"] for s in client.get("/api/sessions").json()]


def test_online(tmp_path, monkeypatch):
    import secrets

    engine = create_engine(
        "sqlite:///" + str(tmp_path / "online.db"),
        connect_args={"check_same_thread": False},
    )
    event.listen(engine, "connect", db.foreign_keys)
    for mod in (db, seed, api):
        monkeypatch.setattr(mod, "engine", engine)
    monkeypatch.setenv("LUMI_ENV", "production")
    monkeypatch.setenv("LUMI_DEMO", "1")
    secret = secrets.token_urlsafe(32)
    monkeypatch.setenv("LUMI_ADMIN_EMAIL", "manager@example.com")
    monkeypatch.setenv("LUMI_ADMIN_PASSWORD", secret)
    with TestClient(api.app, base_url="https://testserver") as c:
        assert not c.get("/api/home").json()["demo"]
        for role in ("admin", "demo"):
            assert (
                c.post(
                    "/api/login",
                    json=dict(email=role + "@lumi.kz", password="Cinema26" + role),
                ).status_code
                == 401
            )
        r = c.post(
            "/api/login", json=dict(email="manager@example.com", password=secret)
        )
        assert "Secure" in r.headers["set-cookie"]
        assert c.get("/api/admin/stats").status_code == 200
    monkeypatch.setenv("LUMI_ADMIN_PASSWORD", secrets.token_urlsafe(32))
    with TestClient(api.app, base_url="https://testserver") as other:
        other.cookies.update(c.cookies)
        assert other.get("/api/admin/stats").status_code == 401


def test_block_demo_database(client, monkeypatch):
    monkeypatch.setenv("LUMI_ENV", "production")
    with pytest.raises(RuntimeError, match="демо"):
        seed.init()


def test_recovery(client):
    c = client
    url = "/api/recovery-key"
    assert c.post(url,json={"password":"wrong-pass"}).status_code == 403
    key = c.post(url,json={"password":"password26"}).json()["recovery"]
    data = dict(email="one@example.com",password="new-password")
    assert c.post("/api/reset",json=dict(data,code="a"*32)).status_code == 400
    payload = dict(data,code=key)
    assert c.post("/api/reset",json=payload).json()["recovery"] != key
    assert c.get("/api/home").json()["user"] is None
    assert c.post("/api/reset",json=payload).status_code == 400
    assert c.post("/api/login",json=dict(data,password="password26")).status_code == 401
    assert c.post("/api/login",json=data).status_code == 200
    assert c.get("/api/admin/stats").status_code == 403
