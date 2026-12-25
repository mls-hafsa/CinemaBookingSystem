import React, { useState, useEffect, useContext, createContext } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Link,
  NavLink,
  Routes,
  Route,
  useNavigate,
  useParams,
  useLocation,
  useSearchParams,
} from "react-router-dom";
import {
  Search,
  MapPin,
  Ticket,
  UserRound,
  ChevronRight,
  ChevronLeft,
  ArrowRight,
  Info,
  Play,
  Pause,
  Printer,
  X,
  Menu,
  ArrowLeft,
} from "lucide-react";
import { QRCodeSVG } from "qrcode.react";
import "@fontsource-variable/manrope";
import "./style.css";
import {
  api,
  money,
  date,
  day,
  places,
  ticketPlaces,
  ticketDate,
  Movie,
  Show,
  Home,
  Booking,
} from "./data";
import Admin from "./Admin";

const Context = createContext<Home>(null!);
const useData = () => useContext(Context);
function Logo() {
  return (
    <Link className="logo" to="/">
      <img src="/logo.svg" alt="" />
      LUMI<span>CINEMA</span>
    </Link>
  );
}
function Poster({ m }: { m: Movie | Booking }) {
  return (
    <img
      className="poster"
      alt={m.title}
      src={"/" + m.poster + ".webp"}
      onError={(e) => (e.currentTarget.src = "/logo.svg")}
    />
  );
}
function Header() {
  const { user } = useData();
  const [menu, set] = useState(false);
  return (
    <header onClick={() => set(false)}>
      <div className="wrap bar">
        <Logo />
        <nav className={menu ? "open" : ""}>
          {["Главная", "Афиша", "Расписание", "Скоро в кино"].map((t, i) => (
            <NavLink key={i} to={["/", "/films", "/times", "/soon"][i]}>
              {t}
            </NavLink>
          ))}
        </nav>
        <div className="tools">
          <Link to="/films?search=1" aria-label="Поиск">
            <Search />
          </Link>
          <span className="city">
            <MapPin size={18} />
            Астана
          </span>
          <Link to="/tickets" className="mine">
            <Ticket size={20} />
            <span>Мои билеты</span>
          </Link>
          <Link className="avatar" aria-label="Профиль" to="/profile">
            {user ? user.name[0] : <UserRound size={19} />}
          </Link>
          <button
            className="hamb"
            aria-label="Меню"
            onClick={(e) => {
              e.stopPropagation();
              set(!menu);
            }}
          >
            {menu ? <X /> : <Menu />}
          </button>
        </div>
      </div>
    </header>
  );
}
function Hero({ movie }: { movie?: Movie }) {
  const list = useData().movies.filter((m) => m.poster < 4 && !m.soon);
  const [i, set] = useState(0),
    [pause, stop] = useState(
      matchMedia("(prefers-reduced-motion: reduce)").matches,
    );
  const m = movie || list[i % list.length];
  useEffect(() => {
    if (movie || pause) return;
    const id = setInterval(() => set((n) => n + 1), 12000);
    return () => clearInterval(id);
  }, [pause, movie]);
  if (!m) return null;
  const go = (n: number) => {
    stop(true);
    set(n);
  };
  return (
    <section className={"hero " + (movie ? "detail" : "")}>
      <div
        key={m.id}
        className="scene"
        style={{
          backgroundImage:
            "url(/" + (m.poster < 4 ? "b" : "") + m.poster + ".webp)",
        }}
      />
      <div className="wrap heroInner">
        {movie && <Poster m={m} />}
        <div className="copy">
          <div className="eyebrow">
            <i />
            {m.soon ? "Скоро в кино" : movie ? "Сейчас в кино" : "Фильм недели"}
          </div>
          <h1>{m.title}</h1>
          <div className="meta">
            <b>{m.age}+</b>
            {m.year}
            <i />
            {m.genre}
            <i />
            {m.length}
          </div>
          <p>{m.description}</p>
          {!movie && (
            <div className="flex gap-3">
              <Link className="primary" to={"/times/" + m.id}>
                <Ticket />
                Выбрать сеанс
              </Link>
              <Link className="secondary" to={"/film/" + m.id}>
                <Info />
                Подробнее
              </Link>
            </div>
          )}
        </div>
        {!movie && (
          <div className="controls">
            <div className="flex items-center gap-2">
              {list.map((v, n) => (
                <button
                  key={v.id}
                  aria-label={v.title}
                  className={n === i % list.length ? "dot lit" : "dot"}
                  onClick={() => go(n)}
                />
              ))}
              <button
                aria-label={pause ? "Продолжить смену" : "Пауза"}
                onClick={() => stop(!pause)}
              >
                {pause ? <Play size={15} /> : <Pause size={15} />}
              </button>
            </div>
            <div className="flex gap-2">
              <button
                aria-label="Предыдущий"
                onClick={() => go(i + list.length - 1)}
              >
                <ChevronLeft />
              </button>
              <button aria-label="Следующий" onClick={() => go(i + 1)}>
                <ChevronRight />
              </button>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
function Heading({ title, path }: { title: string; path?: string }) {
  return (
    <div className="heading">
      <h2>{title}</h2>
      {path && (
        <Link to={path}>
          {path === "/films" ? "Вся афиша" : "Смотреть все"}{" "}
          <ArrowRight size={18} />
        </Link>
      )}
    </div>
  );
}
function Grid({ movies, sessions }: { movies: Movie[]; sessions?: Show[] }) {
  const data = useData();
  return (
    <div className="gridFilms">
      {movies.map((m) => {
        const ss = (sessions || data.sessions).filter(
          (s) => s.movie === m.id && s.free,
        );
        return (
          <article key={m.id}>
            <Link to={"/film/" + m.id}>
              <div className="cover">
                <Poster m={m} />
                <b>{m.age}+</b>
              </div>
              <h3>{m.title}</h3>
            </Link>
            <small>
              {m.genre} · {m.length}
            </small>
            {ss.length > 0 && (
              <>
                <div className="times">
                  {ss.slice(0, 2).map((s) => (
                    <Link key={s.id} to={"/hall/" + s.id}>
                      {date(s.start)}
                    </Link>
                  ))}
                </div>
                <Link className="buy" to={"/times/" + m.id}>
                  Билеты от {money(Math.min(...ss.map((s) => s.price)))}{" "}
                  <ChevronRight size={16} />
                </Link>
              </>
            )}
            {!ss.length && (
              <small>{m.soon ? "Скоро в кино" : "Нет свободных сеансов"}</small>
            )}
          </article>
        );
      })}
    </div>
  );
}
function Line({ s }: { s: Show }) {
  const m = useData().movies.find((m) => m.id === s.movie)!;
  return (
    <Link
      className="line"
      aria-disabled={!s.free}
      to={s.free ? "/hall/" + s.id : "#"}
    >
      <Poster m={m} />
      <strong>
        {s.start.slice(11)}
        <small>{day(s.start)}</small>
      </strong>
      <div className="grow">
        {m.title}
        <small>
          {m.genre} · {m.age}+
        </small>
      </div>
      <div>
        {s.name} · {s.format}
        <small>Свободно {s.free}</small>
      </div>
      <strong>{money(s.price)}</strong>
      <ChevronRight />
    </Link>
  );
}
function Landing() {
  const { movies, sessions } = useData(),
    now = movies.filter((m) => !m.soon);
  return (
    <>
      <Hero />
      <main className="wrap">
        <Heading title="Сейчас в кино" path="/films" />
        <Grid movies={now.slice(0, 5)} />
        <Heading title="Ближайшие сеансы" path="/times" />
        {sessions.slice(0, 4).map((s) => (
          <Line s={s} key={s.id} />
        ))}
        <Heading title="Популярные фильмы" />
        <Grid
          movies={[...now]
            .sort((a, b) => b.sold - a.sold || b.id - a.id)
            .slice(0, 5)}
        />
        <Heading title="Скоро на экранах" path="/soon" />
        <Grid movies={movies.filter((m) => m.soon)} />
        <Heading title="По жанрам" />
        <div className="flex flex-wrap gap-3">
          {[...new Set(now.map((m) => m.genre))].map((g) => (
            <Link
              key={g}
              className="secondary"
              to={"/films?genre=" + encodeURIComponent(g)}
            >
              {g}
            </Link>
          ))}
        </div>
        <Heading title="О кинотеатре" />
        <p>
          Астана · Четыре зала LUMI Cinema. Выбирайте масштаб IMAX, камерный VIP
          на 20 мест или сеансы в залах Standard и Comfort. Покажите QR-код
          билета на входе.
        </p>
      </main>
    </>
  );
}
function Catalog({ soon = false }) {
  const { movies, sessions, days } = useData();
  const [p, set] = useSearchParams(),
    get = (k: string) => p.get(k) || "";
  function field(k: string) {
    return {
      value: get(k),
      onChange: (
        e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
      ) => {
        p.set(k, e.target.value);
        set(p, { replace: true });
      },
    };
  }
  const ss = sessions.filter(
    (s) =>
      s.start.startsWith(get("date")) &&
      (!get("format") || s.format === get("format")),
  );
  const price = (m: Movie) =>
    Math.min(...ss.filter((s) => s.movie === m.id).map((s) => s.price));
  const results = movies.filter(
    (m) =>
      !!m.soon === soon &&
      m.title.toLowerCase().includes(get("q").trim().toLowerCase()) &&
      (!get("genre") || m.genre === get("genre")) &&
      (!get("age") || m.age + "+" === get("age")) &&
      (!(get("format") || get("date")) || price(m) < Infinity),
  );
  results.sort((a, b) =>
    get("sort") === "Название"
      ? a.title.localeCompare(b.title, "ru")
      : get("sort") === "Цена"
        ? price(a) - price(b)
        : get("sort") === "Длительность"
          ? a.duration - b.duration
          : 0,
  );
  function select(k: string, t: string, opts: string[]) {
    return (
      <select aria-label={t} {...field(k)}>
        <option value="">{t}</option>
        {[...new Set(opts)].map((x) => (
          <option key={x} value={x}>
            {k === "date" ? day(x) : x}
          </option>
        ))}
      </select>
    );
  }
  return (
    <main className="wrap">
      <Heading title={soon ? "Скоро в кино" : "Афиша"} />
      <div className="filters">
        <input
          type="search"
          autoFocus={!!get("search")}
          placeholder="Найти фильм"
          {...field("q")}
        />
        {select(
          "genre",
          "Жанр",
          movies.map((m) => m.genre),
        )}
        {select(
          "age",
          "Возраст",
          movies.map((m) => m.age + "+"),
        )}
        {!soon && (
          <>
            {select("date", "Дата", days)}
            {select("format", "Формат", ["2D", "IMAX"])}
          </>
        )}
        {select(
          "sort",
          "Сортировка",
          soon
            ? ["Название", "Длительность"]
            : ["Название", "Цена", "Длительность"],
        )}
        <button onClick={() => set({})}>Сбросить</button>
      </div>
      {results.length ? (
        <Grid movies={results} sessions={ss} />
      ) : (
        <p>Ничего не найдено. Измените условия поиска.</p>
      )}
    </main>
  );
}
function Schedule({ detail = false }) {
  const { movies, sessions, days } = useData(),
    { id } = useParams(),
    m = movies.find((x) => x.id === Number(id));
  const ss = sessions.filter((s) => !id || s.movie === Number(id));
  const [params, change] = useSearchParams();
  const d = params.get("day") || ss[0]?.start.slice(0, 10) || days[0];
  const set = (day: string) => change({ day }, { replace: true });
  const list = ss.filter((s) => s.start.startsWith(d));
  if (id && !m) return <Empty />;
  return (
    <>
      {detail && <Hero movie={m} />}
      <main className="wrap">
        {!m?.soon && (
          <>
            <Heading title={m && !detail ? m.title : "Расписание"} />
            <div className="dates">
              {[
                ...new Set([...days, ...ss.map((s) => s.start.slice(0, 10))]),
              ].map((v, i) => (
                <button
                  key={v}
                  className={d === v ? "primary" : "secondary"}
                  onClick={() => set(v)}
                >
                  {day(v)}
                  <span>
                    {i === 0
                      ? "Сегодня"
                      : i === 1
                        ? "Завтра"
                        : new Date(v + "T12:00").toLocaleDateString("ru", {
                            weekday: "short",
                          })}
                  </span>
                </button>
              ))}
            </div>
            {list.map((s) => (
              <Line key={s.id} s={s} />
            ))}
            {!list.length && (
              <p>На этот день сеансов нет. Выберите другую дату.</p>
            )}
          </>
        )}
        {m && (
          <>
            <Heading title="Похожие фильмы" />
            <Grid
              movies={movies
                .filter((x) => x.id !== m.id)
                .sort(
                  (a, b) =>
                    Number(b.genre === m.genre) - Number(a.genre === m.genre) ||
                    Math.abs(a.age - m.age) - Math.abs(b.age - m.age),
                )
                .slice(0, 5)}
            />
          </>
        )}
      </main>
    </>
  );
}
function Empty() {
  return (
    <main className="wrap">
      <Heading title="Страница недоступна" />
      <Link to="/films">Вернуться в афишу</Link>
    </main>
  );
}
function SavedKey({ code, done }: { code: string; done: () => void }) {
  return (
    <div className="stack">
      <h3>Сохраните резервный код</h3>
      <p>
        Он понадобится, если вы забудете пароль. Код показывается один раз.
        Храните его в менеджере паролей. Предыдущий код больше не действует.
      </p>
      <code
        style={{ overflowWrap: "anywhere", userSelect: "all", fontSize: 18 }}
      >
        {code}
      </code>
      <button className="primary" type="button" onClick={done}>
        Код сохранён
      </button>
    </div>
  );
}
function RecoveryKey() {
  const [open, toggle] = useState(false),
    [code, setCode] = useState(""),
    [error, note] = useState(""),
    [busy, wait] = useState(false);
  if (code)
    return (
      <SavedKey
        code={code}
        done={() => {
          setCode("");
          toggle(false);
        }}
      />
    );
  if (!open)
    return (
      <button className="secondary" onClick={() => toggle(true)}>
        Резервный код
      </button>
    );
  return (
    <form
      className="stack"
      onSubmit={async (e) => {
        e.preventDefault();
        wait(true);
        note("");
        try {
          setCode(
            (
              await api<{ recovery: string }>(
                "recovery-key",
                Object.fromEntries(new FormData(e.currentTarget)),
              )
            ).recovery,
          );
        } catch (e) {
          note((e as Error).message);
        } finally {
          wait(false);
        }
      }}
    >
      <p>
        Создайте код для восстановления пароля. Старый код перестанет работать.
      </p>
      <input
        type="password"
        name="password"
        placeholder="Текущий пароль"
        required
        autoComplete="current-password"
      />
      {error && <em>{error}</em>}
      <button className="secondary" disabled={busy}>
        Создать резервный код
      </button>
      <button type="button" disabled={busy} onClick={() => toggle(false)}>
        Отмена
      </button>
    </form>
  );
}
function Auth({ done }: { done: () => void }) {
  const { demo } = useData();
  const [code, setCode] = useState("");
  const titles = {
    login: "Вход в аккаунт",
    register: "Регистрация",
    reset: "Новый пароль",
  };
  type Mode = keyof typeof titles;
  const [mode, setMode] = useState<Mode>("login"),
    [email, setEmail] = useState(""),
    [err, error] = useState(""),
    [info, note] = useState(""),
    [busy, wait] = useState(false),
    [show, reveal] = useState(false);
  function go(next: Mode, message = "") {
    setMode(next);
    error("");
    note(message);
    reveal(false);
  }
  async function submit(data: Record<string, string>) {
    if (busy) return;
    error("");
    wait(true);
    try {
      const { again, ...body } = data;
      if (again !== undefined && again !== body.password)
        throw Error("Пароли не совпадают");
      const result = await api<{ recovery?: string }>(mode, body);
      if (result.recovery) {
        setCode(result.recovery);
        return;
      }
      if (mode === "reset")
        go("login", "Пароль изменён. Войдите с новым паролем.");
      else done();
    } catch (e) {
      error((e as Error).message);
    } finally {
      wait(false);
    }
  }
  if (code)
    return (
      <SavedKey
        code={code}
        done={() => {
          if (mode === "register") done();
          else {
            setCode("");
            go("login", "Пароль изменён. Войдите с новым паролем.");
          }
        }}
      />
    );
  const repeat = mode === "register" || mode === "reset";
  return (
    <form
      key={mode}
      className="stack"
      onSubmit={(e) => {
        e.preventDefault();
        submit(
          Object.fromEntries(new FormData(e.currentTarget)) as Record<
            string,
            string
          >,
        );
      }}
    >
      <h3>{titles[mode]}</h3>
      {info && <p role="status">{info}</p>}
      {mode === "register" && (
        <input name="name" placeholder="Имя" maxLength={60} required />
      )}
      <input
        required
        type="email"
        name="email"
        autoComplete="username"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        placeholder="Электронная почта"
      />
      {mode === "reset" && (
        <input
          required
          name="code"
          autoComplete="off"
          minLength={16}
          maxLength={80}
          placeholder="Резервный код"
        />
      )}
      {
        <>
          <input
            required
            type={show ? "text" : "password"}
            name="password"
            minLength={8}
            maxLength={128}
            autoComplete={repeat ? "new-password" : "current-password"}
            placeholder={
              mode === "reset"
                ? "Новый пароль от 8 символов"
                : "Пароль от 8 символов"
            }
          />
          {repeat && (
            <input
              required
              type={show ? "text" : "password"}
              name="again"
              autoComplete="new-password"
              placeholder="Повторите пароль"
            />
          )}
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              flexWrap: "wrap",
              gap: 10,
              fontSize: 14,
            }}
          >
            <button type="button" onClick={() => reveal(!show)}>
              {show ? "Скрыть пароль" : "Показать пароль"}
            </button>
            {mode === "login" && (
              <button
                disabled={busy}
                type="button"
                onClick={() =>
                  go(
                    "reset",
                    "Введите почту и одноразовый резервный код, сохранённый при регистрации или в профиле. Если вы ещё вошли на другом устройстве, проверьте сохранённые коды. Для администратора пароль меняется в Railway.",
                  )
                }
              >
                Забыли пароль?
              </button>
            )}
          </div>
        </>
      }
      {err && <em role="alert">{err}</em>}
      <button className="primary" disabled={busy}>
        {busy
          ? "Подождите…"
          : {
              login: "Войти",
              register: "Создать аккаунт",
              reset: "Сохранить пароль",
            }[mode]}
      </button>
      {demo && mode === "login" && (
        <button
          type="button"
          disabled={busy}
          className="secondary"
          onClick={() =>
            submit({ email: "demo@lumi.kz", password: "Cinema26demo" })
          }
        >
          Войти как демо-зритель
        </button>
      )}
      <button
        type="button"
        disabled={busy}
        onClick={() => go(mode === "login" ? "register" : "login")}
      >
        {mode === "login" ? "Зарегистрироваться" : "Вернуться ко входу"}
      </button>
    </form>
  );
}
function Profile({ refresh }: { refresh: () => void }) {
  const { user } = useData();
  return (
    <main className="wrap narrow">
      <Heading title="Профиль" />
      {user ? (
        <div className="stack">
          <h3>{user.name}</h3>
          <p>{user.email}</p>
          {!user.admin && <RecoveryKey />}
          <Link className="primary" to="/tickets">
            Мои билеты
          </Link>
          {!!user.admin && (
            <Link className="secondary" to="/admin">
              Администрирование
            </Link>
          )}
          <button onClick={() => api("logout", {}).then(refresh)}>Выйти</button>
        </div>
      ) : (
        <Auth done={refresh} />
      )}
    </main>
  );
}
function Chair() {
  return (
    <svg viewBox="0 0 40 38" fill="currentColor">
      <rect x="5" y="2" width="30" height="25" rx="7" />
      <path d="M1 21Q1 18 4 18T7 21V28H33V21Q33 18 36 18T39 21V31Q39 34 35 34V36H30V34H10V36H5V34Q1 34 1 31Z" />
    </svg>
  );
}
function Hall({ refresh }: { refresh: () => void }) {
  const { id } = useParams(),
    { sessions, movies, user } = useData(),
    nav = useNavigate();
  const s = sessions.find((v) => v.id === Number(id)),
    m = movies.find((v) => v.id === s?.movie);
  type MapData = { map: number[][]; taken: number[]; price: number };
  const [map, load] = useState<MapData>(),
    [seats, select] = useState<number[]>([]),
    [total, price] = useState(0),
    [checkout, next] = useState(false),
    [err, error] = useState(""),
    [busy, wait] = useState(false);
  function reload() {
    api<MapData>("sessions/" + id)
      .then(load)
      .catch((e) => error(e.message));
  }
  useEffect(() => {
    reload();
    const timer = window.setInterval(() => {
      if (!document.hidden && !busy) reload();
    }, 12000);
    return () => window.clearInterval(timer);
  }, [id, busy]);
  useEffect(() => {
    if (map && seats.some((n) => map.taken.includes(n))) {
      next(false);
      error("Часть мест только что заняли. Проверьте оставшийся выбор.");
      select(seats.filter((n) => !map.taken.includes(n)));
    }
  }, [map]);
  useEffect(() => {
    let current = true;
    price(0);
    if (seats.length)
      api<{ total: number }>("quote", { sid: Number(id), seats })
        .then((v) => current && price(v.total))
        .catch((e) => {
          if (current) {
            error(e.message);
            reload();
            select([]);
          }
        });
    return () => {
      current = false;
    };
  }, [seats, id]);
  if (!s || !m) return <Empty />;
  async function confirm() {
    wait(true);
    try {
      const b = await api<{ id: string; total: number }>("bookings", {
        sid: Number(id),
        seats,
      });
      if (b.total !== total)
        throw Error("Цена изменилась. Выберите места заново.");
      await api("bookings/" + b.id + "/confirm", {});
      nav("/ticket/" + b.id);
    } catch (e) {
      error((e as Error).message);
      next(false);
      select([]);
      reload();
      wait(false);
    }
  }
  return (
    <main className="wrap">
      <button
        className="back"
        disabled={busy}
        onClick={() =>
          checkout
            ? next(false)
            : nav("/times/" + m.id + "?day=" + s.start.slice(0, 10))
        }
      >
        <ArrowLeft size={17} />
        {checkout ? "Изменить места" : "К сеансам"}
      </button>
      <h2>{checkout ? "Подтверждение заказа" : "Выберите места"}</h2>
      <em>{err}</em>
      <div className="hallGrid">
        <section className="auditorium">
          {checkout ? (
            <div className="stack">
              <h2>{m.title}</h2>
              <p>
                {date(s.start)} · {s.name} · {s.format}
              </p>
              <p>{places(seats, s.cols)}</p>
              <p>Проверьте сеанс и места. Оплата не требуется.</p>
              {!user && <Auth done={refresh} />}
            </div>
          ) : (
            <>
              <div className="hallInfo">
                <strong>{s.name}</strong>
                <span>{s.format}</span>
                <span>
                  Свободно{" "}
                  {map ? map.map.flat().length - map.taken.length : s.free}
                </span>
              </div>
              <div className="screen">ЭКРАН</div>
              {map?.map.map((row, r) => (
                <div key={r} className="row">
                  <span>{r + 1}</span>
                  {row.map((n, j) => {
                    const taken = map.taken.includes(n),
                      on = seats.includes(n),
                      label =
                        r +
                        1 +
                        " ряд, " +
                        (j + 1) +
                        " место · " +
                        (taken ? "занято" : money(map.price));
                    return (
                      <button
                        key={n}
                        title={label}
                        aria-label={label}
                        aria-pressed={on}
                        disabled={taken || busy}
                        className={
                          "seat " +
                          (j === row.length / 2 && row.length >= 8
                            ? "aisle"
                            : "")
                        }
                        onClick={() => {
                          error("");
                          select(
                            on ? seats.filter((x) => x !== n) : [...seats, n],
                          );
                        }}
                      >
                        <Chair />
                        <b>{taken ? "×" : on ? "✓" : j + 1}</b>
                      </button>
                    );
                  })}
                  <span>{r + 1}</span>
                </div>
              ))}
              <div className="legend">
                {["Свободно", "Выбрано", "Занято"].map((t) => (
                  <span key={t}>
                    <Chair />
                    {t}
                  </span>
                ))}
              </div>
            </>
          )}
        </section>
        <aside className="stack">
          <div className="flex items-center gap-4">
            <Poster m={m} />
            <div>
              <h3>{m.title}</h3>
              <p>{date(s.start)}</p>
              {s.name} · {s.format}
            </div>
          </div>
          <hr />
          {seats.length ? (
            <div className="picks">
              {seats.map((n) => (
                <button
                  key={n}
                  disabled={busy}
                  aria-label={"Убрать " + places([n], s.cols)}
                  onClick={() => {
                    next(false);
                    select(seats.filter((x) => x !== n));
                  }}
                >
                  {places([n], s.cols)} <X size={15} />
                </button>
              ))}
            </div>
          ) : (
            <p>Выберите место на схеме</p>
          )}
          <div>
            Билетов — {seats.length} × {money(map?.price ?? s.price)}
          </div>
          <div className="summary">
            <h3>Итого　{money(total)}</h3>
            <button
              disabled={!total || busy || (checkout && !user)}
              className="primary"
              onClick={() => {
                if (checkout) confirm();
                else {
                  next(true);
                  scrollTo(0, 0);
                }
              }}
            >
              {busy ? "Оформляем…" : checkout ? "Подтвердить" : "Продолжить"}
            </button>
          </div>
        </aside>
      </div>
    </main>
  );
}
const group = (t: Booking) =>
  t.status === "cancelled"
    ? "Отменённые"
    : t.past
      ? "Прошедшие"
      : "Предстоящие";
function Tickets({ refresh }: { refresh: () => void }) {
  const { id } = useParams(),
    { user } = useData();
  const [orders, set] = useState<Booking[]>(),
    [err, error] = useState(""),
    [asking, ask] = useState("");
  function load() {
    if (user)
      api<Booking[] | Booking>("bookings" + (id ? "/" + id : ""))
        .then((v) => set(Array.isArray(v) ? v : [v]))
        .catch((e) => error(e.message));
  }
  useEffect(load, [id, user?.email]);
  if (!user) return <Profile refresh={refresh} />;
  function render(t: Booking) {
    const active = group(t) === "Предстоящие";
    return (
      <section key={t.id} className="mb-8">
        <div className="ticket">
          <div className="paper">
            <Logo />
            <div className="flex gap-5 items-center">
              <Poster m={t} />
              <div>
                <h2>{t.title}</h2>
                <h3>
                  {ticketDate(t.start)} · {t.name}
                </h3>
                <p>{ticketPlaces(t)}</p>
              </div>
            </div>
            <small>№ {t.id}</small>
          </div>
          <div className="stub">
            {id && active && (
              <QRCodeSVG value={t.id} size={136} marginSize={3} />
            )}
            <strong>{money(t.total)}</strong>
            <small>Билетов — {t.seats.length}</small>
            <span className={active ? "text-green-400" : ""}>
              {active
                ? "Подтверждён"
                : t.status === "cancelled"
                  ? "Отменён"
                  : "Сеанс прошёл"}
            </span>
          </div>
        </div>
        <div className="actions">
          {id ? (
            <>
              <button className="primary" onClick={() => print()}>
                <Printer />
                Печать / PDF
              </button>
              <Link to="/tickets">Мои билеты</Link>
              <Link to="/">Главная</Link>
            </>
          ) : (
            <Link className="primary" to={"/ticket/" + t.id}>
              Открыть билет
            </Link>
          )}
          {active ? (
            asking === t.id ? (
              <>
                <button
                  className="secondary"
                  onClick={async () => {
                    try {
                      await api("bookings/" + t.id + "/cancel", {});
                      load();
                      refresh();
                    } catch (e) {
                      error((e as Error).message);
                    }
                    ask("");
                  }}
                >
                  Да, освободить места
                </button>
                <button onClick={() => ask("")}>Нет</button>
              </>
            ) : (
              <button onClick={() => ask(t.id)}>Отменить заказ</button>
            )
          ) : (
            <Link to="/films">Выбрать фильм</Link>
          )}
        </div>
      </section>
    );
  }
  return (
    <main className="wrap history">
      <Heading title={id ? "Электронный билет" : "Мои билеты"} />
      <em>{err}</em>
      {!orders && !err && "Загрузка…"}
      {id
        ? orders?.map(render)
        : ["Предстоящие", "Прошедшие", "Отменённые"].map((g) => (
            <div key={g}>
              <h3 className="my-5">{g}</h3>
              {orders?.some((t) => group(t) === g) ? (
                orders.filter((t) => group(t) === g).map(render)
              ) : (
                <p>Нет билетов</p>
              )}
            </div>
          ))}
    </main>
  );
}
function App() {
  const [home, set] = useState<Home>(),
    [err, error] = useState(""),
    { pathname } = useLocation();
  function refresh() {
    api<Home>("home")
      .then((v) => {
        set(v);
        error("");
      })
      .catch((e) => error(e.message));
  }
  useEffect(() => {
    scrollTo(0, 0);
    refresh();
  }, [pathname]);
  if (err)
    return (
      <button className="primary" onClick={refresh}>
        {err} · Повторить
      </button>
    );
  if (!home) return <div className="wrap py-20">Загрузка афиши…</div>;
  return (
    <Context.Provider value={home}>
      <Header />
      <Routes key={pathname}>
        <Route path="/" element={<Landing />} />
        <Route path="/films" element={<Catalog />} />
        <Route path="/soon" element={<Catalog soon />} />
        <Route path="/times/:id?" element={<Schedule />} />
        <Route path="/film/:id" element={<Schedule detail />} />
        <Route path="/hall/:id" element={<Hall refresh={refresh} />} />
        <Route path="/profile" element={<Profile refresh={refresh} />} />
        {["/tickets", "/ticket/:id"].map((p) => (
          <Route path={p} key={p} element={<Tickets refresh={refresh} />} />
        ))}
        <Route
          path="/admin"
          element={
            home.user?.admin ? (
              <Admin data={home} refresh={refresh} />
            ) : (
              <Profile refresh={refresh} />
            )
          }
        />
        <Route path="*" element={<Empty />} />
      </Routes>
      <footer>
        <div className="wrap flex flex-wrap items-center justify-between gap-5">
          <Logo />
          <Link to="/films">Афиша</Link>
          <Link to="/times">Расписание</Link>
          <span>© LUMI Cinema · Астана</span>
        </div>
      </footer>
    </Context.Provider>
  );
}
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>,
);
