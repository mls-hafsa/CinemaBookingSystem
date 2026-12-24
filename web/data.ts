export type Movie = {
  id: number;
  title: string;
  description: string;
  genre: string;
  age: number;
  year: number;
  duration: number;
  length: string;
  poster: number;
  soon: number;
  sold: number;
};
export type Show = {
  id: number;
  movie: number;
  hall: number;
  name: string;
  cols: number;
  format: string;
  start: string;
  price: number;
  free: number;
};
export type Booking = {
  id: string;
  sid: number;
  title: string;
  poster: number;
  cols: number;
  name: string;
  seats: number[];
  positions: [number, number][];
  start: string;
  total: number;
  status: string;
  past: boolean;
};
export type Home = {
  demo: boolean;
  movies: Movie[];
  sessions: Show[];
  days: string[];
  halls: { id: number; name: string }[];
  user: null | { name: string; email: string; admin: number };
};
export async function api<T = unknown>(
  path: string,
  data?: unknown,
  method = data ? "POST" : "GET",
): Promise<T> {
  const r = await fetch("/api/" + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: data ? JSON.stringify(data) : undefined,
  }).catch(() => {
    throw Error("Нет связи с сервером");
  });
  if (!r.ok) throw Error((await r.json()).detail || "Ошибка запроса");
  return r.json();
}
export const money = (n: number) => n.toLocaleString("ru") + " ₸";
export const day = (s: string) =>
  new Date(s.slice(0, 10) + "T12:00").toLocaleDateString("ru", {
    day: "numeric",
    month: "short",
  });
export const date = (s: string) => day(s) + " · " + s.slice(11, 16);
export const places = (seats: number[], cols: number) =>
  seats
    .map(
      (n) => Math.ceil(n / cols) + " ряд, " + (((n - 1) % cols) + 1) + " место",
    )
    .join(" • ");

export const ticketPlaces = (t: Booking) =>
  t.positions.map(([r, n]) => r + " ряд, " + n + " место").join(" • ");
export const ticketDate = (v: string) =>
  new Date(v.slice(0, 10) + "T12:00").toLocaleDateString("ru", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }) +
  " · " +
  v.slice(11, 16);
