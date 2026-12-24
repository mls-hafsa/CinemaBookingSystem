import { useState, useEffect } from "react";
import {
  Home,
  api,
  Booking,
  date,
  ticketPlaces,
  ticketDate,
  money,
} from "./data";
export default function Admin({
  data,
  refresh,
}: {
  data: Home;
  refresh: () => void;
}) {
  const [stats, set] = useState<{
      metrics: Record<string, number>;
      orders: Booking[];
    }>(),
    [tab, choose] = useState("Фильмы"),
    [id, edit] = useState(0),
    [msg, note] = useState(""),
    [search, find] = useState(""),
    [status, filter] = useState("");
  useEffect(() => {
    api<NonNullable<typeof stats>>("admin/stats")
      .then(set)
      .catch((e) => note(e.message));
  }, [data]);
  const film = tab === "Фильмы",
    orders = tab === "Заказы",
    m = data.movies.find((x) => x.id === id),
    s = data.sessions.find((x) => x.id === id);
  async function save(path: string, body: object, method = "POST") {
    try {
      await api(path, body, method);
      note("Сохранено");
      edit(0);
      refresh();
    } catch (e) {
      note((e as Error).message);
    }
  }
  return (
    <main className="wrap">
      <h2 className="my-8">Управление кинотеатром</h2>
      <p>Ближайшие сеансы и история заказов</p>
      <div className="metrics">
        {Object.entries(stats?.metrics || {}).map(([k, v]) => (
          <div key={k}>
            <small>{k}</small>
            <h2>{v}</h2>
          </div>
        ))}
      </div>
      <h3>Популярные фильмы</h3>
      <p>
        {[...data.movies]
          .sort((a, b) => b.sold - a.sold)
          .slice(0, 3)
          .map((v) => v.title + " — " + v.sold)
          .join(" • ")}
      </p>
      <div className="actions">
        {["Фильмы", "Сеансы", "Заказы"].map((t) => (
          <button
            key={t}
            className={tab === t ? "primary" : "secondary"}
            onClick={() => {
              choose(t);
              edit(0);
              note("");
            }}
          >
            {t}
          </button>
        ))}
      </div>
      <em>{msg}</em>
      {orders ? (
        <>
          <input
            placeholder="Номер заказа"
            onChange={(e) => find(e.target.value)}
          />
          <select onChange={(e) => filter(e.target.value)}>
            <option value="">Все статусы</option>
            <option value="confirmed">Подтверждён</option>
            <option value="cancelled">Отменён</option>
          </select>
          {stats?.orders
            .filter((t) => t.id.includes(search) && t.status.includes(status))
            .map((t) => (
              <div className="stack my-3" key={t.id}>
                {t.id} · {t.title} · {ticketDate(t.start)} · {t.name} ·{" "}
                {ticketPlaces(t)} · {money(t.total)} ·{" "}
                {t.status === "cancelled" ? "Отменён" : "Подтверждён"}
                {!t.past && t.status === "confirmed" && (
                  <button
                    className="secondary"
                    onClick={() => save("bookings/" + t.id + "/cancel", {})}
                  >
                    Отменить заказ
                  </button>
                )}
              </div>
            ))}
        </>
      ) : (
        <>
          <select value={id} onChange={(e) => edit(+e.target.value)}>
            <option value="0">Добавить</option>
            {film
              ? data.movies.map((x) => (
                  <option value={x.id} key={x.id}>
                    {x.title}
                  </option>
                ))
              : data.sessions.map((x) => (
                  <option value={x.id} key={x.id}>
                    {date(x.start)} · {x.name} ·{" "}
                    {data.movies.find((v) => v.id === x.movie)?.title}
                  </option>
                ))}
          </select>
          <form
            key={tab + id}
            className="stack mt-4"
            onSubmit={(e) => {
              e.preventDefault();
              const obj = Object.fromEntries(new FormData(e.currentTarget));
              save(
                "admin/" +
                  (film ? "movies" : "sessions") +
                  (id ? "/" + id : ""),
                obj,
                id ? "PUT" : "POST",
              );
            }}
          >
            {film ? (
              <>
                <label>
                  Название
                  <input required name="title" defaultValue={m?.title} />
                </label>
                <label>
                  Жанр
                  <input required name="genre" defaultValue={m?.genre} />
                </label>
                <label>
                  Описание
                  <textarea
                    required
                    name="description"
                    defaultValue={m?.description}
                  />
                </label>
                <label>
                  Год
                  <input
                    required
                    name="year"
                    type="number"
                    defaultValue={m?.year || 2026}
                  />
                </label>
                <label>
                  Возраст
                  <input
                    required
                    name="age"
                    type="number"
                    defaultValue={m?.age ?? 12}
                  />
                </label>
                <label>
                  Минуты
                  <input
                    required
                    name="duration"
                    type="number"
                    defaultValue={m?.duration}
                  />
                </label>
                <div className="flex flex-wrap gap-3">
                  {Array.from({ length: 12 }, (_, i) => (
                    <label key={i}>
                      <img width="60" src={"/" + i + ".webp"} />
                      <input
                        type="radio"
                        name="poster"
                        value={i}
                        defaultChecked={i === (m?.poster ?? 0)}
                      />
                    </label>
                  ))}
                </div>
                <label>
                  Скоро{" "}
                  <input
                    type="checkbox"
                    name="soon"
                    defaultChecked={!!m?.soon}
                  />
                </label>
              </>
            ) : (
              <>
                <select name="movie" defaultValue={s?.movie}>
                  {data.movies
                    .filter((v) => !v.soon)
                    .map((v) => (
                      <option key={v.id} value={v.id}>
                        {v.title}
                      </option>
                    ))}
                </select>
                <select name="hall" defaultValue={s?.hall}>
                  {data.halls.map((v) => (
                    <option key={v.id} value={v.id}>
                      {v.name}
                    </option>
                  ))}
                </select>
                <label>
                  Начало
                  <input
                    type="datetime-local"
                    required
                    name="start"
                    defaultValue={s?.start}
                  />
                </label>
                <label>
                  Цена
                  <input
                    type="number"
                    required
                    name="price"
                    defaultValue={s?.price}
                  />
                </label>
              </>
            )}
            <button className="primary">Сохранить</button>
            {film && !!id && (
              <button
                type="button"
                onClick={() => save("admin/movies/" + id, {}, "DELETE")}
              >
                Архивировать
              </button>
            )}
          </form>
        </>
      )}
    </main>
  );
}
