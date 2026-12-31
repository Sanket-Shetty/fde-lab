// Everything this app knows about the metrics API.
export type Day = {
  store_city: string;
  orders: number;
  revenue_inr: string; // money comes as text
};

export async function loadDay(date: string): Promise<Day[]> {
  const response = await fetch(`/v1/revenue?start=${date}&end=${date}`);
  if (!response.ok) throw new Error(`The API answered ${response.status}`);
  const report = await response.json();
  return report.days;
}
