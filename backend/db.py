from fastapi import Request
import os
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine, event, text

engine = create_engine(
    "sqlite:///" + os.getenv("LUMI_DB", "lumi.db"),
    connect_args={"timeout": 15, "check_same_thread": False},
)


@event.listens_for(engine, "connect")
def foreign_keys(conn, _):
    conn.execute("PRAGMA foreign_keys=ON")


def now():
    return datetime.now(timezone(timedelta(hours=5))).replace(tzinfo=None)


def transaction(request: Request):
    with engine.begin() as db:
        db.exec_driver_sql("BEGIN" if request.method == "GET" else "BEGIN IMMEDIATE")
        yield db


def query(db, sql, **params):
    return db.execute(text(sql), params)


def rows(db, sql, **params):
    return [dict(r) for r in query(db, sql, **params).mappings()]


def one(db, sql, **params):
    result = rows(db, sql, **params)
    return result[0] if result else None


schema = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,admin INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS recovery(uid INTEGER PRIMARY KEY REFERENCES users(id),digest TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS tokens(token TEXT PRIMARY KEY,uid INTEGER REFERENCES users(id),expires TEXT);
CREATE TABLE IF NOT EXISTS movies(id INTEGER PRIMARY KEY,title TEXT NOT NULL,genre TEXT,duration INTEGER,age INTEGER,description TEXT,year INTEGER,poster INTEGER,soon INTEGER DEFAULT 0,archived INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS halls(id INTEGER PRIMARY KEY,name TEXT UNIQUE,rows INTEGER,cols INTEGER);
CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY,movie INTEGER REFERENCES movies(id),hall INTEGER REFERENCES halls(id),start TEXT,price INTEGER CHECK(price>0), UNIQUE(hall,start));
CREATE INDEX IF NOT EXISTS timeline ON sessions(start);
CREATE TABLE IF NOT EXISTS bookings(id TEXT PRIMARY KEY,uid INTEGER REFERENCES users(id),sid INTEGER REFERENCES sessions(id),price INTEGER,status TEXT CHECK(status IN ('pending','confirmed','cancelled')),created TEXT, UNIQUE(id,sid));
CREATE INDEX IF NOT EXISTS history ON bookings(uid,created);
CREATE TABLE IF NOT EXISTS booking_seats(bid TEXT REFERENCES bookings(id), sid INTEGER REFERENCES sessions(id),seat INTEGER,active INTEGER NOT NULL DEFAULT 0 CHECK(active IN (0,1)),PRIMARY KEY(bid,seat),FOREIGN KEY(bid,sid) REFERENCES bookings(id,sid));
CREATE UNIQUE INDEX IF NOT EXISTS occupied ON booking_seats(sid,seat) WHERE active=1;
CREATE TABLE IF NOT EXISTS seeded(day TEXT PRIMARY KEY)
"""

