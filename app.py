import streamlit as st

from models.loader import load_data
from services.payments import payment_status
from services.attendance import attendance_rate
from services.alerts import generate_alerts

st.title("PASTRIES Admin System")

students, payments, register = load_data()

menu = st.sidebar.radio(
    "Menu",
    ["Dashboard", "Students", "Payments", "Register", "Alerts"]
)

if menu == "Dashboard":
    st.subheader("Overview")

    st.metric("Students", len(students))

    paid_count = sum(
        payment_status(payments, sid) == "PAID"
        for sid in students["student_id"]
    )

    st.metric("Paid Students", paid_count)

elif menu == "Students":
    st.subheader("Students")
    st.dataframe(students)

elif menu == "Payments":
    st.subheader("Payments")
    st.dataframe(payments)

elif menu == "Register":
    st.subheader("Register")
    st.dataframe(register)

elif menu == "Alerts":
    st.subheader("Risk Alerts")

    alerts = generate_alerts(students, payments, register)

    for sid, issue, level in alerts:
        st.warning(f"{sid} — {issue} ({level})")
