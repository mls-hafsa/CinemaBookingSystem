class CinemaHall:
    def __init__(self, name, rows, seats_per_row):
        self.name = name
        self.rows = rows
        self.seats_per_row = seats_per_row

    def total_seats(self):
        return self.rows * self.seats_per_row

    def is_valid_seat(self, seat):
        return type(seat) is int and 1 <= seat <= self.total_seats()

    def get_all_seats(self):
        result = list(range(1, self.total_seats() + 1))
        return result

    def get_hall_map(self):
        result = []
        seats = self.get_all_seats()
        for i in range(self.rows):
            start = i * self.seats_per_row
            end = start + self.seats_per_row
            result.append(seats[start:end])
        return result

    def get_seat_position(self, seat):
        if not self.is_valid_seat(seat):
            return None
        res = self.get_hall_map()
        for i in range(self.rows):
            for j in range(self.seats_per_row):
                if res[i][j] == seat:
                    row = i + 1
                    column = j + 1
                    return (row, column)
