class Booking:
    def __init__(self, booking_id, session, seats, status="pending"):
        self.booking_id = booking_id
        self.session = session
        self.seats = list(seats)
        self.price = session.price
        self.status = status

    def validate_seats(self):
        """Проверяем всю группу до первого вызова Session.book."""
        if len(self.seats) == 0:
            raise ValueError("Выберите хотя бы одно место")
        for seat in self.seats:
            if not self.session.hall.is_valid_seat(seat):
                raise ValueError("Укажите целые номера мест в пределах зала")
            if seat in self.session.booked:
                raise ValueError("Место уже занято. Выберите другое.")
        if len(self.seats) != len(set(self.seats)):
            raise ValueError("Места не должны повторяться")
        return True

    def ch_selected_seats(self):
        """Сохраняем исходный способ проверки в консольном примере."""
        try:
            return self.validate_seats()
        except ValueError:
            return False

    def confirm(self, age=None):
        if self.status != "pending":
            raise ValueError("Заказ уже обработан")
        if age is not None and not self.session.movie.is_allowed(age):
            raise ValueError(f"Возрастное ограничение фильма — {self.session.movie.age_limit}+")
        self.validate_seats()
        for seat in self.seats:
            self.session.book(seat)
        self.status = "confirmed"

    def cancel(self):
        if self.status != "confirmed":
            raise ValueError("Отменить можно только подтверждённый заказ")
        if not set(self.seats).issubset(self.session.booked):
            raise ValueError("Не все места заказа заняты")
        for seat in self.seats:
            self.session.cancel(seat)
        self.status = "cancelled"

    @property
    def total(self):
        return self.price * len(self.seats)

    def get_info(self):
        return (
            f"Заказ №{self.booking_id} · {self.status}\n"
            f"{self.session.movie.title} · {self.session.hall.name}\n"
            f"{self.session.date} {self.session.time}\n"
            f"Места {self.seats} · {self.total} ₸"
        )

    def ticket(self):
        """Текст билета с координатами каждого кресла."""
        if self.status != "confirmed":
            raise ValueError("У этого заказа нет действующего билета")
        hall = self.session.hall
        lines = [
            f"LUMI CINEMA   /   БИЛЕТ №{self.booking_id}",
            f"{self.session.movie.title}   •   {self.session.movie.age_limit}+",
            f"{self.session.date}   {self.session.time}   •   Зал {hall.name}",
        ]
        for seat in self.seats:
            row, column = hall.get_seat_position(seat)
            lines.append(f"№{seat:02}   •   Ряд {row}   •   Место в ряду {column}")
        lines.append(f"Итого   {self.total} ₸")
        return "\n".join(lines)
