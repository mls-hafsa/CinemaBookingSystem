# SQLite

Схема хранится в [backend/db.py](../backend/db.py). PK обозначает первичный ключ, FK — ссылку на другую запись. INTEGER хранит числа и признаки 0/1, TEXT — строки, идентификаторы и даты ISO по времени Астаны. Цены — целые тенге.

| Таблица | Поля |
|---|---|
| users | id INTEGER PK, name TEXT, email TEXT UNIQUE, password TEXT (хеш Argon2), admin INTEGER |
| tokens | token TEXT PK, uid INTEGER FK users.id, expires TEXT |
| movies | id INTEGER PK, title TEXT, genre TEXT, duration INTEGER (мин), age INTEGER, description TEXT, year INTEGER, poster INTEGER (индекс иллюстрации), soon INTEGER, archived INTEGER |
| halls | id INTEGER PK, name TEXT UNIQUE, rows INTEGER, cols INTEGER |
| sessions | id INTEGER PK, movie INTEGER FK movies.id, hall INTEGER FK halls.id, start TEXT, price INTEGER > 0 |
| bookings | id TEXT PK (UUID), uid INTEGER FK users.id, sid INTEGER FK sessions.id, price INTEGER за место на момент создания, status TEXT, created TEXT |
| booking_seats | bid TEXT FK bookings.id, sid INTEGER FK sessions.id, seat INTEGER, active INTEGER. PK (bid, seat) |
| seeded | day TEXT PK, дата, для которой уже создавалось расписание |

У одного зрителя много заказов. Каждый относится к одному сеансу. Каждое место заказа хранится отдельно. В таблице booking_seats поле sid повторяет bookings.sid для индекса по сеансу и креслу. Сервис заполняет оба значения из одного параметра. Составной внешний ключ (bid, sid) ссылается на уникальную пару (id, sid) в bookings и исключает связь с чужим сеансом. Внешние ключи включаются при подключении. Обход API прямым редактированием БД не предусмотрен.

```sql
CREATE UNIQUE INDEX IF NOT EXISTS occupied
ON booking_seats(sid, seat) WHERE active=1;
```

Например, два черновика могут содержать место 7 сеанса 25. После первого подтверждения индекс содержит пару (25, 7). Вторая попытка активировать её невозможна. Отмена меняет active на 0, сохраняя номер в истории. Пара (26, 7) независима. Дополнительные индексы ускоряют поиск по началу показа и истории зрителя. Уникальная пара (hall, start) защищает от двух одинаковых начал. Пересечения разной продолжительности проверяет service.conflict.

Для резервной копии остановите сервер и скопируйте lumi.db в закрытую папку. Для чистой демонстрации укажите другое имя LUMI_DB перед запуском. База содержит токены входа и хеши, её нельзя добавлять в Git.
