"""How Streamlit works. Run: uv run streamlit run demos/st_hello.py"""

import streamlit as st

print("the script runs from the top")

name = st.text_input("Your name", "Priya")
st.write(f"Hello {name}!")

count = 0
if st.button("Plain counter"):
    count += 1
st.write("Plain:", count)

if "clicks" not in st.session_state:
    st.session_state.clicks = 0
if st.button("Counter with memory"):
    st.session_state.clicks += 1
st.write("With memory:", st.session_state.clicks)
