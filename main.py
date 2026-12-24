"""Учебная касса LUMI Cinema. Все заказы хранятся до выхода из программы."""

from models.movie import Movie
from models.cinema_hall import CinemaHall
from models.session import Session
from models.booking import Booking


def create_data():
    movie1 = Movie("Интерстеллар", "Фантастика", 169, 12, "Экспедиция за пределы Солнечной системы.")
    movie2 = Movie("Дюна", "Фантастика", 155, 16, "Борьба за пустынную планету Арракис.")
    movie3 = Movie("Рататуй", "Мультфильм", 111, 0, "Крысёнок Реми мечтает стать поваром.")
    movies = [movie1, movie2, movie3]

    vip = CinemaHall("VIP", 4, 5)
    standard = CinemaHall("Standard", 6, 8)
    date = "25.12.2026"
    sessions = [
        Session(movie1, vip, date, "14:00", 2500),
        Session(movie2, standard, date, "16:00", 2000),
        Session(movie3, vip, date, "18:00", 1500),
        Session(movie1, standard, date, "20:00", 2000),
    ]
    return movies, sessions


def title(text):
    print()
    print(f" {text} ".center(56, "═"))


def read_number(prompt, minimum, maximum):
    while True:
        answer = input(prompt).strip()
        if answer.isdecimal() and len(answer) <= 9:
            number = int(answer)
            if minimum <= number <= maximum:
                return number
        print(f"Введите целое число от {minimum} до {maximum}.")


def show_movies(movies):
    title("АФИША")
    for i, movie in enumerate(movies, 1):
        print(f"\n{i:02}  {movie.title}  •  {movie.age_limit}+")
        print(f"    {movie.genre}  •  {movie.get_duration('ru')}")
        print(f"    {movie.description}")


def show_sessions(sessions):
    title("РАСПИСАНИЕ")
    for i, session in enumerate(sessions, 1):
        print(f"\n[{i}] {session.time}  {session.movie.title}  {session.movie.age_limit}+")
        print(f"    {session.date}  •  {session.hall.name}  •  {session.price} ₸")
        print(f"    Свободно {len(session.available_seats())} из {session.hall.total_seats()}")


def show_hall(session):
    title(f"{session.hall.name}  •  {session.movie.title}  •  {session.time}")
    print("Э К Р А Н".center(8 + session.hall.seats_per_row * 4))
    for row, seats in enumerate(session.hall.get_hall_map(), 1):
        print(f"Ряд {row:02}  ", end="")
        for seat in seats:
            print("[XX]" if seat in session.booked else f"[{seat:02}]", end="")
        print()
    print(f"\n[XX] занято   •   Свободно {len(session.available_seats())}")


def book_ticket(session, orders):
    show_hall(session)
    if not session.available_seats():
        print("Все места заняты.")
        return
    seat = read_number("Номер в скобках (0 — назад) > ", 0, session.hall.total_seats())
    if seat == 0:
        return
    if seat in session.booked:
        print("Это кресло уже занято.")
        return
    age = read_number("Возраст зрителя > ", 0, 130)
    order = Booking(len(orders) + 1, session, [seat])
    try:
        order.confirm(age)
    except ValueError as error:
        print(error)
        return
    orders.append(order)
    title("БРОНЬ ПОДТВЕРЖДЕНА")
    print(order.ticket())


def show_tickets(orders):
    title("МОИ БИЛЕТЫ")
    active = [order for order in orders if order.status == "confirmed"]
    if not active:
        print("Действующих билетов нет.")
    for order in active:
        print(order.ticket())
        print("─" * 42)
    return active


def cancel_ticket(orders):
    active = show_tickets(orders)
    if not active:
        return
    number = read_number("Номер билета (0 — назад) > ", 0, len(orders))
    if number == 0:
        return
    order = orders[number - 1]
    if order.status != "confirmed":
        print("Билет уже отменён.")
        return
    if read_number(f"Отменить билет №{number}? 1 — да, 0 — нет > ", 0, 1):
        order.cancel()
        print("Билет отменён. Место снова свободно.")


def show_statistics(session):
    title(f"{session.movie.title}  •  {session.time}")
    print(f"Всего мест     {session.hall.total_seats()}")
    print(f"Занято         {len(session.booked)}")
    print(f"Свободно       {len(session.available_seats())}")
    print(f"Заполненность  {session.occupancy():.1f}%")
    print(f"Выручка        {session.revenue()} ₸")


def main():
    movies, sessions = create_data()
    orders = []
    print("Учебная касса. Брони хранятся до выхода и не влияют на сайт.")
    while True:
        title("LUMI CINEMA")
        print("[1] Афиша              [2] Расписание")
        print("[3] Схема зала         [4] Забронировать билет")
        print("[5] Отменить билет     [6] Статистика сеанса")
        print("[7] Мои билеты         [0] Выход")
        choice = read_number("Выберите действие > ", 0, 7)
        if choice == 0:
            break
        if choice == 1:
            show_movies(movies)
        elif choice == 2:
            show_sessions(sessions)
        elif choice == 5:
            cancel_ticket(orders)
        elif choice == 7:
            show_tickets(orders)
        else:
            show_sessions(sessions)
            number = read_number("Номер сеанса (0 — назад) > ", 0, len(sessions))
            if number == 0:
                continue
            session = sessions[number - 1]
            if choice == 3:
                show_hall(session)
            elif choice == 4:
                book_ticket(session, orders)
            elif choice == 6:
                show_statistics(session)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nКасса закрыта.")
