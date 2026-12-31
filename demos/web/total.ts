// Three cities, with money as text, like our API sends it.
type Day = { store_city: string; revenue_inr: string };

const days: Day[] = [
  { store_city: "Pune", revenue_inr: "3977.00" },
  { store_city: "Delhi", revenue_inr: "4351.00" },
  { store_city: "Mumbai", revenue_inr: "4365.00" },
];

let total = 0;
for (const day of days) {
  total = total + day.revenue_inr;
}
console.log("total:", total);
