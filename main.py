from models.movie import Movie
from models.cinema_hall import CinemaHall
from models.session import Session
from models.booking import Booking


def demo():
    hall = CinemaHall("VIP", 4, 5)

    print(hall.total_seats())  # 20
    print(hall.is_valid_seat(0))  # False
    print(hall.is_valid_seat(1))  # True
    print(hall.is_valid_seat(20))  # True
    print(hall.is_valid_seat(21))  # False
    print(hall.get_all_seats())  # [1, 2, ..., 20]
    print(hall.get_hall_map())
    print(hall.get_seat_position(1))  # (1, 1)
    print(hall.get_seat_position(5))  # (1, 5)
    print(hall.get_seat_position(6))  # (2, 1)
    print(hall.get_seat_position(13))  # (3, 3)
    print(hall.get_seat_position(20))  # (4, 5)
    print(hall.get_seat_position(21))  # None
    movie1 = Movie("Интерстеллар", "Фантастика", 169, 12, "Космос")
    hall1 = CinemaHall("VIP", 4, 5)
    session1 = Session(movie1, hall1, "25.12.2026", "18:00", 2500)
    booking1 = Booking(1, session1, [1, 2, 5], "pending")
    print(session1.movie.title)
    print(session1.hall.name)
    print(session1.hall.total_seats())
    print(session1.book(5))
    print(session1.booked)
    session1.book(3)
    session1.book(5)
    session1.book(7)

    print(session1.get_info())
    print(booking1.booking_id)
    print(booking1.session.movie.title)
    print(booking1.session.hall.name)
    print(booking1.seats)
    print(booking1.booking_id)
    print(booking1.session.movie.title)
    print(booking1.session.hall.name)
    print(booking1.seats)
    print(booking1.status)
    print(booking1.ch_selected_seats())

    # После освобождения места 5 можно подтвердить всю группу.
    session1.cancel(5)
    booking1.confirm()
    print(booking1.get_info())
    booking1.cancel()
    print(booking1.status)


if __name__ == "__main__":
    demo()
