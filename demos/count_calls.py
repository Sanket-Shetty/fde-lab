"""Six clicks in the dashboard. How often does it call the API? (The API must be running.)"""

from collections import Counter

import streamlit as st
from streamlit.testing.v1 import AppTest

from fde_lab.metrics_client import MetricsClient

calls: Counter[str] = Counter()
real_send = MetricsClient._send


def counting_send(self, method, path, **kwargs):
    calls[path] += 1
    return real_send(self, method, path, **kwargs)


MetricsClient._send = counting_send

for name, forget in (("without cache", True), ("with cache", False)):
    st.cache_data.clear()
    calls.clear()
    app = AppTest.from_file("../ui/app.py", default_timeout=20).run()
    for city in ("Pune", "Delhi", "Mumbai", "Bengaluru", "Hyderabad"):
        if forget:
            st.cache_data.clear()
        app.multiselect[0].select(city).run()
    print(f"{name:<14}", dict(calls))
