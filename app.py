import streamlit as st
import pandas as pd

st.title("PASTRIES Admin System")

students = pd.read_csv("students.csv")
payments = pd.read_csv("payments.csv")
register = pd.read_csv("register.csv")

menu = st.sidebar.radio("Menu", ["Dashboard", "Students", "Payments", "Register", "Alerts"])

def payment_status(student_id):
    s = payments[payments["student_id"] == student_id]
    if s.empty:
        return "NO RECORD"
    return "PAID" if s["amount"].sum() >= 20 else "PARTIAL"

def attendance_rate(student_id):
    r = register[register["student_id"] == student_id]
    if len(r) == 0:
        return 0
    return r["present"].mean()

def risk_score(status, attendance):
    score = 0
    if status != "PAID":
        score += 2
    if attendance == 0:
        score += 3
    if attendance < 0.5:
        score += 1
    return score

def severity(score):
    if score >= 4:
        return "HIGH"
    if score >= 2:
        return "MEDIUM"
    return "LOW"

if menu == "Dashboard":
    st.subheader("Overview")

    total_risk = 0

    for sid in students["student_id"]:
        total_risk += risk_score(payment_status(sid), attendance_rate(sid))

    st.metric("Students", len(students))
    st.metric("Total Risk Load", total_risk)

elif menu == "Students":
    st.dataframe(students)

elif menu == "Payments":
    st.dataframe(payments)

elif menu == "Register":
    st.dataframe(register)

elif menu == "Alerts":
    st.subheader("Risk Register")

    alerts = []

    for sid in students["student_id"]:
        status = payment_status(sid)
        attendance = attendance_rate(sid)

        score = risk_score(status, attendance)

        if score > 0:
            alerts.append({
                "student_id": sid,
                "risk_score": score,
                "severity": severity(score),
                "payment_status": status,
                "attendance": round(attendance, 2)
            })

    if len(alerts) == 0:
        st.success("System stable")
    else:
        st.dataframe(pd.DataFrame(alerts))
