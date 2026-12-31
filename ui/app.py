"""FreshCart store dashboard. Run: uv run streamlit run ui/app.py"""

from datetime import date

import pandas as pd
import streamlit as st

from fde_lab import metrics_client
from fde_lab.metrics_client import ApiError, MetricsClient, rupees

NOVEMBER = (date(2026, 11, 1), date(2026, 11, 30))

st.set_page_config(page_title="FreshCart stores", page_icon="🛒", layout="wide")


@st.cache_resource
def api() -> MetricsClient:
    """One client for everybody, created once."""
    return metrics_client.connect()


@st.cache_data(ttl=60, show_spinner="Asking the API...")
def load_revenue(start: date, end: date) -> pd.DataFrame:
    """The answer is kept for 60 seconds, so most clicks don't call the API."""
    return api().revenue(start, end)


def revenue_tab() -> None:
    picked = st.date_input("Period", NOVEMBER)
    if len(picked) != 2:  # the user has clicked only the first day so far
        st.info("Now pick the last day.")
        return
    days = load_revenue(*picked)
    if days.empty:
        st.info("No orders in this period.")
        return
    cities = st.multiselect("Cities", sorted(days["store_city"].unique()), placeholder="All cities")
    if cities:
        days = days[days["store_city"].isin(cities)]

    revenue, orders, delivered = st.columns(3)
    revenue.metric("Revenue (delivered, incl. GST)", rupees(days["revenue_inr"].sum()))
    orders.metric("Orders", int(days["orders"].sum()))
    share = days["delivered_orders"].sum() / days["orders"].sum()
    delivered.metric("Delivered", f"{share:.0%}")

    names = {"order_date": "Day", "store_city": "City", "revenue_inr": "Rupees"}
    chart = days.rename(columns=names)
    st.bar_chart(chart, x="Day", y="Rupees", color="City")
    st.download_button("Download as CSV", days.to_csv(index=False), "freshcart_revenue.csv")


def orders_tab() -> None:
    status = st.selectbox("Status", ["all", "pending", "delivered", "cancelled", "returned"])
    if st.session_state.get("status") != status:  # another status: back to the first page
        st.session_state.status, st.session_state.after = status, 0
    page = api().orders(st.session_state.after, None if status == "all" else status)
    st.dataframe(page["items"], hide_index=True)
    if page["next_after"] and st.button("Next page"):
        st.session_state.after = page["next_after"]
        st.rerun()


def report_tab() -> None:
    with st.form("issue", clear_on_submit=True):
        order_id = st.number_input("Order number", min_value=1, value=None, placeholder="1105")
        problem = st.text_area("What is wrong?", max_chars=500)
        sent = st.form_submit_button("Send")
    if sent and order_id:
        number = api().report_issue(int(order_id), problem)
        st.success(f"Thank you! This is issue number {number}.")
    elif sent:
        st.warning("Please fill in the order number.")


st.title("FreshCart stores")
for tab, show in zip(
    st.tabs(["Revenue", "Orders", "Report a problem"]),
    [revenue_tab, orders_tab, report_tab],
    strict=True,
):
    with tab:
        try:
            show()
        except ApiError as err:
            st.error(str(err))
