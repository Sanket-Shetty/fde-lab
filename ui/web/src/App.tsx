import { useEffect, useState } from "react";
import { type Day, loadDay } from "./api";

const rupees = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

function CityCard({ day }: { day: Day }) {
  return (
    <li className="card">
      <h2>{day.store_city}</h2>
      <p className="money">{rupees.format(Number(day.revenue_inr))}</p>
      <p>{day.orders} orders</p>
    </li>
  );
}

export default function App() {
  const [date, setDate] = useState("2026-11-21");
  const [days, setDays] = useState<Day[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let old = false; // becomes true when the user has already picked another date
    loadDay(date)
      .then((result) => {
        if (old) return;
        setDays(result);
        setError("");
      })
      .catch((err: Error) => {
        if (old) return;
        setDays([]); // no number is better than a wrong number
        setError(err.message);
      });
    return () => {
      old = true;
    };
  }, [date]);

  const total = days.reduce((sum, day) => sum + Number(day.revenue_inr), 0);

  return (
    <main>
      <h1>FreshCart{days.length > 0 && `: ${rupees.format(total)}`}</h1>
      <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
      {error && <p className="error">{error}</p>}
      <ul>
        {days.map((day) => (
          <CityCard key={day.store_city} day={day} />
        ))}
      </ul>
    </main>
  );
}
