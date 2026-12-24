class Session:
    def __init__(self, movie, hall, date, time, price):
        self.movie = movie
        self.hall = hall
        self.date = date
        self.time = time
        self.price = price
        self.booked = set()

    def book(self, seat):
        if self.hall.is_valid_seat(seat) and seat not in self.booked:
            self.booked.add(seat)
            return True
        else:
            return False

    def cancel(self, seat):
        if not self.hall.is_valid_seat(seat):
            return False
        elif seat not in self.booked:
            return False
        else:
            self.booked.discard(seat)
            return True

    def available_seats(self):
        result = set(self.hall.get_all_seats()) - self.booked
        return sorted(result)

    def revenue(self):
        return self.price * len(self.booked)

    def occupancy(self):
        result = (len(self.booked) / self.hall.total_seats()) * 100
        return result

    def get_info(self):
        movie_info = self.movie.get_info()
        session_info = {
            "Кинозал": self.hall.name,
            "Дата": self.date,
            "Время": self.time,
            "Цена билета": self.price,
            "Всего мест": self.hall.total_seats(),
            "Свободно": len(self.available_seats()),
            "Занято": len(self.booked),
            "Заполненность": self.occupancy(),
            "Выручка": self.revenue()
        }
        string = "\n".join(f"{key}: {value}" for key, value in session_info.items())
        return movie_info + "\n" + string
