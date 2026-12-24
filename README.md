<div align="center">

<img src="web/public/logo.svg" width="64" alt="LUMI">

# LUMI Cinema

**Бронирование билетов в кинотеатр · Астана**

Python 3.12 / 3.14 · FastAPI · SQLite · React · TypeScript · Vite

[**Открыть LUMI Cinema**](https://lumi-cinema-production-a6b2330d.up.railway.app/) · [Скачать ZIP](https://github.com/mls-hafsa/CinemaBookingSystem/archive/refs/heads/main.zip) · [Установка](#быстрый-запуск-на-windows) · [Развёртывание](docs/HOSTING.md) · [Тесты](docs/TESTING.md)

</div>

![Афиша LUMI Cinema](screenshots/home.png)

Выберите фильм, сеанс и несколько кресел. После подтверждения в личном кабинете появится билет с QR-кодом. До начала показа заказ можно отменить целиком.

| Схема зала | Электронный билет |
|---|---|
| ![Зал](screenshots/hall.png) | ![Билет](screenshots/ticket.png) |

## Как устроено бронирование

- Зритель выбирает из четырёх залов. Схема показывает свободные места и обновляется каждые 12 секунд.
- Сервер рассчитывает стоимость в тенге. Если другой зритель успел занять хотя бы одно кресло, вся группа отклоняется.
- Администратор управляет фильмами, расписанием и заказами. Между показами в одном зале предусмотрено 15 минут на уборку.

[Апрель в Париже](screenshots/paris.png) · [Все экраны](screenshots) · [Исходные классы](models) · [История разработки](CHANGES.md)

## Демонстрация классов Python

Запустите [demo_models.py](demo_models.py) командой `python demo_models.py`. Пример строит зал на 20 мест, бронирует места 13 и 14, проверяет повторное бронирование и отменяет заказ. Данные сайта не изменяются.

## Быстрый запуск на Windows

1. Установите 64-битный Python 3.12 или 3.14 с Python Launcher или добавьте python в PATH. Распакуйте ZIP в отдельную папку с правом записи.
2. При наличии интернета запустите setup.bat. Скрипт создаст .venv-lumi и установит зависимости. В ZIP есть web/dist. При установке из Git без dist нужен также Node.js 22.12+ с npm.
3. Запустите start.bat или выполните .\start.ps1 из PowerShell. Откройте [сайт](http://127.0.0.1:8000) и [Swagger](http://127.0.0.1:8000/docs). Для остановки нажмите Ctrl+C в терминале.
4. Для повторного запуска достаточно start.bat. Таблицы в lumi.db создаются автоматически, доступ к интернету для интерфейса не требуется. Swagger по умолчанию загружает ресурсы из сети. Схема JSON доступна локально по /openapi.json.

**PyCharm.** Откройте папку с run.py через File → Open. После setup.bat выберите Settings → Python Interpreter → Add Local Interpreter → Existing и укажите .venv-lumi\Scripts\python.exe. Запустите run.py зелёной кнопкой. Используйте один способ запуска за раз.

Если порт занят, в PowerShell выполните `$env:LUMI_PORT="8010"`, затем `.\start.bat`. Для отключения браузера задайте LUMI_BROWSER=0. LUMI_DB задаёт путь к файлу SQLite. Переменные читаются из окружения процесса.

### Проверка на Linux или macOS

При наличии web/dist достаточно выполнить команды из корневой папки.

```sh
python3 -m venv .venv-lumi
source .venv-lumi/bin/activate
python -m pip install -r requirements.txt
python run.py
```

## Локальная демонстрация

Учебные аккаунты создаются при запуске run.py. В Docker и Railway они отключены. [Как создать администратора на сервере](docs/HOSTING.md).

| Роль | Вход | Пароль |
|---|---|---|
| Зритель | demo@lumi.kz | Cinema26demo |
| Администратор | admin@lumi.kz | Cinema26admin |

Это общедоступные учебные аккаунты. Используйте локально без личных данных. До создания новой БД можно задать LUMI_DEMO_PASSWORD и LUMI_ADMIN_PASSWORD. Кнопка быстрого входа использует стандартный учебный пароль. LUMI_DEMO=0 отключает создание демо-аккаунтов, уже существующие записи сохраняются.

1. Откройте «Афиша» → «Горизонт событий» → «Завтра» и выберите время.
2. Выберите два места. Убедитесь, что сумма пришла с сервера. Нажмите «Продолжить», затем «Войти как демо-зритель» и «Подтвердить».
3. Обновите страницу, покажите QR-код и печать в PDF. Через «Мои билеты» отмените заказ и вернитесь в тот же зал.
4. Выйдите через профиль. Войдите как администратор, откройте «Администрирование», найдите заказ и попробуйте добавить пересекающийся сеанс.

## Технологии и структура

React, TypeScript, React Router, Tailwind CSS, Lucide и Vite формируют интерфейс. FastAPI под Uvicorn принимает JSON, Pydantic проверяет типы, SQLAlchemy выполняет параметризованные запросы к SQLite. Argon2 защищает пароли. QRCodeSVG кодирует только UUID заказа. Шрифт Manrope хранится локально с лицензией OFL.

```text
main.py                 консольный пример исходной логики
models/                 Movie, CinemaHall, Session и Booking
run.py                  запуск одного сервера
backend/
  api.py                HTTP, аккаунты, роли, управление и статика
  service.py            заказы и расписание
  db.py, seed.py        схема, транзакции, данные при запуске
web/
  main.tsx, Admin.tsx   страницы и элементы управления
  data.ts, style.css    типы, клиент запросов, стили
  public/               постеры, панорамы, логотип, лицензия
tests/                  pytest, перезапуск и браузер
screenshots/            снимки работающего приложения
docs/                   материалы для защиты
```

```mermaid
classDiagram
Session o-- Movie
Session o-- CinemaHall
Booking --> Session
class Movie {
  +get_duration()
  +is_allowed(age)
}
class CinemaHall {
  +get_hall_map()
  +is_valid_seat(n)
}
class Session {
  +book(n)
  +cancel(n)
  +occupancy()
}
class Booking {
  +validate_seats()
  +confirm()
  +cancel()
}
```

```mermaid
erDiagram
    users ||--o{ tokens : has
    users ||--o{ bookings : owns
    movies ||--o{ sessions : shown
    halls ||--o{ sessions : hosts
    sessions ||--o{ bookings : receives
    bookings ||--|{ booking_seats : includes
    sessions ||--o{ booking_seats : identifies
```

## Основные запросы

Все пути ниже начинаются с /api. В браузере авторизация передаётся cookie.

| Метод | Путь | Действие |
|---|---|---|
| GET | /home, /movies, /movies/{id}, /halls | Начальные данные и каталог |
| GET | /sessions, /sessions/{id} | Будущие показы, карта и занятые места |
| POST | /quote, /bookings | Расчёт и создание черновика по sid и seats |
| POST | /bookings/{id}/confirm, /bookings/{id}/cancel | Подтверждение и отмена |
| GET | /bookings, /bookings/{id} | История и билет владельца |
| POST | /register, /login, /logout | Аккаунт |
| GET | /admin/stats | Заказы и показатели |
| POST, PUT | /admin/movies, /admin/sessions | Создание, изменение по пути с /{id} |
| DELETE | /admin/movies/{id} | Архивация |

## Разработка и проверка

Для сборки перейдите в web, выполните `npm ci` и `npm run build`, перезапустите Python. В режиме разработки можно запустить `npm run dev` рядом с API на порте 8000. После активации виртуальной среды из корня выполните `python -m pytest -q` и `python tests/restart_check.py`.

[Архитектура](docs/ARCHITECTURE.md) · [База данных](docs/DATABASE.md) · [Проверки](docs/TESTING.md) · [Защита](docs/DEFENSE.md) · [Разбор кода](docs/LEARNING_GUIDE.md)

## Ограничения и развитие

Учебный режим без платежей, отправки писем, проверки документов и сканера на входе. Возрастная маркировка информационная. Расписание дополняется при запуске и каждый час. Выбор мест до подтверждения не блокирует их для других. Карта обновляется при открытии, после конфликта и каждые 12 секунд в активном окне. Для администрирования доступна коллекция из 12 постеров. Для остальных фильмов за пределами четырёх основных баннеров фон страницы использует постер. Черновики остаются в БД без автоматической очистки. Изменение названия фильма отражается и в истории. База рассчитана на локальную демонстрацию, одновременно записывает только один запрос. Для публичного сервиса понадобятся миграции, отдельная настройка доступа, HTTPS, ограничение попыток входа, резервное копирование, нагрузочные тесты и обновление мест в реальном времени.

