"""Консольная демонстрация классов без сервера и изменения базы данных."""

from models.movie import Movie
from models.cinema_hall import CinemaHall
from models.session import Session
from models.booking import Booking


def demo():
    movie = Movie("Интерстеллар", "Фантастика", 169, 12, "Космос")
    hall = CinemaHall("VIP", 4, 5)
    session = Session(movie, hall, "25.12.2026", "18:00", 2500)
    print(movie.title, movie.get_duration())
    for row in hall.get_hall_map():
        print(row)
    print("Место 13 (ряд, кресло)", hall.get_seat_position(13))
    print("Место 21 существует?", hall.is_valid_seat(21))

    order = Booking(1, session, [13, 14])
    order.confirm()
    print("Заняты", sorted(session.booked))
    print("Свободно", len(session.available_seats()))
    print("Сумма", session.revenue(), "₸")
    print("Заполнение", session.occupancy(), "%")
    print("Можно повторно занять 13?", session.book(13))

    order.cancel()
    print("После отмены свободно", len(session.available_seats()))


if __name__ == "__main__":
    demo()
