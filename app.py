import streamlit as st

from services.db import init_db
from services.db_schema import init_extended_schema
from services.auth_db import init_auth_tables
from services.session import init_session, get_user

from models.loader import load_data
from services.payments import student_payment_summary, overdue_students

students, payments, register = load_data()

# -------------------------
# INIT SYSTEM
# -------------------------
init_db()
init_extended_schema()
init_auth_tables()
init_session()

st.set_page_config(page_title="PASTRIES", layout="wide")

st.title("🥐 PASTRIES System")

user = {"username": "dev", "role": "admin"}

# -------------------------
# LOAD DATA  (THIS WAS MISSING — THIS IS THE FIX)
# -------------------------
students, payments, register = load_data()

# -------------------------
# NAVIGATION
# -------------------------
# -------------------------
# CONSOLIDATED NAVIGATION
# -------------------------

menu = st.sidebar.radio(
    "PASTRIES Navigation",
    [
        "Dashboard",

        # STUDENTS CORE
        "Students",
        "Register",

        # FINANCE PIPELINE (CONSOLIDATED)
        "1. Upload Bank Data",
        "2. Reconciliation",
        "3. Financial Overview",
        "4. Alerts"
    ]
)

# -------------------------
# ROUTING
# -------------------------
if menu == "Dashboard":
    st.subheader("Overview")
    st.metric("Students", len(students))

elif menu == "1. Upload Bank Data":
    st.switch_page("pages/3_Upload_Bank_CSV.py")

elif menu == "2. Reconciliation":
    st.switch_page("pages/4_Reconciliation.py")

elif menu == "3. Financial Overview":
    st.switch_page("pages/7_Financial_Overview.py")

elif menu == "4. Alerts":
    st.switch_page("pages/6_Alerts.py")
