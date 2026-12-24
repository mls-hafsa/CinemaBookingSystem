class Movie:
    def __init__(self, title, genre, duration, age_limit, description):
        self.title = title
        self.genre = genre
        self.duration = duration
        self.age_limit = age_limit
        self.description = description

    def get_duration(self, language="en"):
        hour = self.duration // 60
        minute = self.duration % 60
        if language == "ru":
            return f"{hour} ч {minute} мин"
        return f"{hour} h {minute} min"

    def get_info(self):
        info = self.__dict__.copy()
        info["duration"] = self.get_duration()
        return "\n".join(f"{key}:{value}" for key, value in info.items())

    def is_allowed(self, age):
        return age >= self.age_limit


if __name__ == "__main__":
    movie1 = Movie(
        "Интерстеллар", "Фантастика", 169, 12, "Путешествие исследователей через космос"
    )
    movie2 = Movie("Дюна", "Фантастика", 155, 16, "fantasy film about duna")
    movie3 = Movie("рататуй", "	Мультфильм", 111, 0, "multfilm about two friends")
    print(movie1.get_info())
    print(movie1.get_info())
    print(movie1.duration)

    print(movie2.is_allowed(15))
    print(movie2.is_allowed(16))
    print(movie2.is_allowed(17))
