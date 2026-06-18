import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd

from core.data_loader import (
    load_all,
    save_students,
    save_memberships,
    save_contacts,
    save_medical,
    save_addons,
    save_enrolments
)

from config.settings import (
    MEMBERSHIP_PRICES,
    SIBLING_PRICES,
    DEFAULT_ENROLMENT_FEE,
    ADDON_PRICES
)

# 🧭 PAGE CONFIG
st.set_page_config(page_title="Glaze", layout="wide")

# 🧭 LOAD DATA (SOURCE OF TRUTH)
students, attendance, payments, medical, contacts, memberships, addons, enrolments = load_all()

# 🧭 TITLE
st.title("GLAZE")
st.caption("Guiding Light Admin Zone Ecosystem")

col1, col2 = st.columns(2)

st.write("Use tabs below to navigate 👈")

# -----------------------------
# 🧠 SAFETY CLEANUP
# -----------------------------
payments = payments.dropna(subset=["student_id"])

students["full_name"] = students["full_name"].astype(str).str.strip()

# -----------------------------
# 📊 MONTH STRUCTURE
# -----------------------------
months = ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"]

# -----------------------------
# 📊 PAYMENT VIEW
# -----------------------------
payments[months] = payments[months].apply(pd.to_numeric, errors="coerce").fillna(0)

payments["total_paid"] = payments[months].sum(axis=1)

student_payment_view = students.merge(
    payments[["student_id"] + months + ["total_paid"]],
    on="student_id",
    how="left"
)

student_payment_view["total_paid"] = student_payment_view["total_paid"].fillna(0)

student_payment_view["payment_status"] = student_payment_view["total_paid"].apply(
    lambda x: "PAID" if x > 0 else "UNPAID"
)

# -----------------------------
# 📊 MASTER TRACKER
# -----------------------------
tracker = students.copy()

for m in months:
    if m not in tracker.columns:
        tracker[m] = 0

tracker[months] = tracker[months].apply(pd.to_numeric, errors="coerce").fillna(0)

tracker["total_paid"] = tracker[months].sum(axis=1)

# SAFE STATUS HANDLING
if "status" not in tracker.columns:
    tracker["status"] = "Current"
else:
    tracker["status"] = tracker["status"].fillna("Current")

# -----------------------------
# 🧭 TABS
# -----------------------------

# -----------------------------
# 👩‍🎓 TAB 1: STUDENTS
# -----------------------------
tab1, tab2, tab3 = st.tabs(["Students", "Payments", "Master Tracker"])

with tab1:
    st.subheader("Students")

    selected_student = st.selectbox(
        "Open student details",
        students["full_name"].tolist()
    )

    if selected_student:

        student = students[
            students["full_name"] == selected_student
        ].iloc[0]

        st.divider()
        st.subheader(student["full_name"])

        col1, col2 = st.columns(2)

        with col1:

            # -----------------------------
            # 🧾 STUDENT DETAILS (DISPLAY ONLY)
            # -----------------------------

            st.write("Student Details")

            st.write(
                "Name:",
                student["full_name"]
            )

            st.write(
                "Date of Birth:",
                student["dob"]
            )

            contact_record = contacts[
                contacts["student_id"] == student["student_id"]
            ]

            if not contact_record.empty:

                contact = contact_record.iloc[0]

                st.write(
                    "Parent:",
                    contact["guardian_name"]
                )

                st.write(
                    "Mobile:",
                    str(contact["Parent 1 Mobile"]).replace(".0","")
                )

                st.write(
                    "Email:",
                    contact["Parent 1 Email"]
                )

        with col2:

            # -----------------------------
            # 📌 STATUS / MEMBERSHIP / MEDICAL
            # -----------------------------

            st.write(
                "Status:",
                student["status"]
            )


            # -----------------------------
            # 🩺 MEDICAL & PERMISSIONS
            # -----------------------------

            medical_record = medical[
                medical["student_id"] == student["student_id"]
            ]

            if not medical_record.empty:

                medical_info = medical_record.iloc[0]

                st.write(
                    "Need to knows:",
                    medical_info["medical_notes"]
                )

                st.write(
                    "Media consent:",
                    medical_info["media_consent"]
                )


            # -----------------------------
            # 🎭 MEMBERSHIP
            # -----------------------------

            membership_record = memberships[
                memberships["student_id"] == student["student_id"]
            ]

            if not membership_record.empty:

                membership = membership_record.iloc[0]

                st.write(
                    "Membership:",
                    membership["membership_type"]
                )

                classes = []

                if membership["drama"]:
                    classes.append("Drama")

                if membership["filmmaking"]:
                    classes.append("Filmmaking")

                st.write(
                    "Classes:",
                    ", ".join(classes)
                )

                st.write(
                    "Sibling Position:",
                    membership["sibling_position"]
                )

                st.write(
                    "Monthly Fee:",
                    f"£{membership['monthly_fee']}"
                )


        # -----------------------------
        # ➕ ADD-ONS
        # -----------------------------

        addon_records = addons[
            addons["student_id"] == student["student_id"]
        ]

        if not addon_records.empty:

            st.write("Add-ons")

            for _, addon in addon_records.iterrows():

                st.write(
                    "•",
                    addon["addon_name"]
                )

       # -----------------------------
        # 📚 CLASSES / COURSES SUMMARY
        # -----------------------------

        classes = []

        membership_record = memberships[
            memberships["student_id"] == student["student_id"]
        ]

        if not membership_record.empty:

            membership = membership_record.iloc[0]

            if membership["drama"]:
                classes.append("Drama")

            if membership["filmmaking"]:
                classes.append("Filmmaking")


        enrolment_records = enrolments[
            enrolments["student_id"] == student["student_id"]
        ]

        if not enrolment_records.empty:

            for _, course in enrolment_records.iterrows():
                classes.append(course["course_name"])

        st.divider()

        st.write(
            "Classes attended:",
            ", ".join(classes) if classes else "None"
        )

        st.write(
            "Shoot Dates:",
            "To add"
        )


        # -----------------------------
        # 🎬 ENROLMENTS
        # -----------------------------

        st.divider()

        st.subheader("Courses")

        enrolment_records = enrolments[
            enrolments["student_id"] == student["student_id"]
        ]

        if not enrolment_records.empty:

            for _, course in enrolment_records.iterrows():

                st.write(
                    course["course_name"],
                    f"£{course['fee']}"
                )

        else:

            st.write("No enrolments recorded")


        # -----------------------------
        # ✏️ EDIT STUDENT
        # -----------------------------

        edit_mode = st.toggle(
            "Edit Student",
            value=False
        )

        if edit_mode:

            # -----------------------------
            # 📌 STATUS
            # -----------------------------

            new_status = st.selectbox(
                "Status",
                [
                    "Current",
                    "Taster",
                    "Former"
                ],
                index=[
                    "Current",
                    "Taster",
                    "Former"
                ].index(student["status"])
            )

            # -----------------------------
            # 📚 CLASSES / COURSES SUMMARY
            # -----------------------------

            st.divider()

            st.write(
                "Classes attended:",
                ", ".join(classes) if classes else "None"
            )

            st.write(
                "Shoot Dates:",
                "To add"
            )


            # -----------------------------
            # 🎬 COURSES / ENROLMENTS
            # -----------------------------

            st.divider()

            st.subheader("Courses")

            enrolment_records = enrolments[
                enrolments["student_id"] == student["student_id"]
            ]

            if not enrolment_records.empty:

                for _, course in enrolment_records.iterrows():

                    st.write(
                        course["course_name"],
                        f"£{course['fee']}"
                    )

            else:

                st.write("No enrolments recorded")


            # -----------------------------
            # 🎭 CLASSES
            # -----------------------------

            st.write(
                "Current Classes:",
                ", ".join(classes) if classes else "None"
            )


            # -----------------------------
            # 👨‍👩‍👧 PARENT / GUARDIAN DETAILS
            # -----------------------------

            parent_col1, parent_col2 = st.columns(2)

            with parent_col1:

                st.write("Parent / Guardian 1")

                parent_name = st.text_input(
                    "Name",
                    value=contacts.loc[
                        contacts["student_id"] == student["student_id"],
                        "guardian_name"
                    ].iloc[0]
                )

                parent_email = st.text_input(
                    "Email",
                    value=contacts.loc[
                        contacts["student_id"] == student["student_id"],
                        "Parent 1 Email"
                    ].iloc[0]
                )

                parent_mobile = st.text_input(
                    "Mobile",
                    value=str(
                        contacts.loc[
                            contacts["student_id"] == student["student_id"],
                            "Parent 1 Mobile"
                        ].iloc[0]
                    ).replace(".0","")
                )


            with parent_col2:

                st.write("Parent / Guardian 2")

                parent2_name = st.text_input(
                    "Name",
                    value=contacts.loc[
                        contacts["student_id"] == student["student_id"],
                        "Parent 2 Name"
                    ].iloc[0]
                )

                parent2_email = st.text_input(
                    "Email",
                    value=contacts.loc[
                        contacts["student_id"] == student["student_id"],
                        "Parent 2 Email"
                    ].iloc[0]
                )

                parent2_mobile = st.text_input(
                    "Mobile",
                    value=str(
                        contacts.loc[
                            contacts["student_id"] == student["student_id"],
                            "Parent 2 Mobile"
                        ].iloc[0]
                    ).replace(".0","")
                )


            st.divider()


            # -----------------------------
            # 🩺 MEDICAL / PERMISSIONS
            # -----------------------------

            medical_col1, medical_col2 = st.columns(2)

            with medical_col1:

                st.write("Medical Notes")

                notes = st.text_area(
                    "Notes",
                    value=medical.loc[
                        medical["student_id"] == student["student_id"],
                        "medical_notes"
                    ].iloc[0]
                )


            with medical_col2:

                st.write("Media Consent")

                media_consent = st.text_input(
                    "Consent",
                    value=medical.loc[
                        medical["student_id"] == student["student_id"],
                        "media_consent"
                    ].iloc[0]
                )


            st.divider()


            # -----------------------------
            # 🎒 PACKAGES / FAMILY
            # -----------------------------

            st.write("Packages")

            offers = st.text_input(
                "Packages",
                value=""
            )


            st.write("Siblings")

            siblings = st.text_input(
                "Sibling(s)",
                value=""
            )


            # -----------------------------
            # 💳 MEMBERSHIP
            # -----------------------------

            membership_record = memberships[
                memberships["student_id"] == student["student_id"]
            ]

            if not membership_record.empty:

                membership_index = membership_record.index[0]
                membership = membership_record.iloc[0]


                membership_type = st.selectbox(
                    "Membership Type",
                    list(MEMBERSHIP_PRICES.keys()),
                    index=list(
                        MEMBERSHIP_PRICES.keys()
                    ).index(
                        membership["membership_type"]
                    )
                )


                drama = st.checkbox(
                    "Drama",
                    value=bool(membership["drama"])
                )


                filmmaking = st.checkbox(
                    "Filmmaking",
                    value=bool(membership["filmmaking"])
                )


                sibling_position = st.selectbox(
                    "Sibling Position",
                    [
                        "1st Child",
                        "2nd Child",
                        "3rd+ Child"
                    ],
                    index=[
                        "1st Child",
                        "2nd Child",
                        "3rd+ Child"
                    ].index(
                        membership["sibling_position"]
                    )
                )


                if sibling_position == "1st Child":

                    monthly_fee = MEMBERSHIP_PRICES[membership_type]

                else:

                    monthly_fee = SIBLING_PRICES[sibling_position]


                st.write(
                    "Monthly Fee:",
                    f"£{monthly_fee}"
                )


            if st.button("Save Student Changes"):

                save_students(students)

                save_contacts(contacts)

                save_medical(medical)

                save_memberships(memberships)

                st.success(
                    "Student updated"
                )

                st.rerun()

with tab2:
    st.subheader("Payments")

    st.subheader("Payment Summary")

    latest_month = None

    for m in reversed(months):
        if m in payments.columns:
            latest_month = m
            break


    current_ids = students[
        students["status"] == "Current"
    ]["student_id"]


    current_payments = payments[
        payments["student_id"].isin(current_ids)
    ]


    total_received = current_payments[months].sum().sum()

    if latest_month:
        latest_total = current_payments[latest_month].sum()
    else:
        latest_total = 0


    paid_students = current_payments["student_id"].nunique()


    payment_status = payments.merge(
        students[["student_id", "status"]],
        on="student_id",
        how="left"
    )


    outstanding = payment_status[
        (payment_status["status"] == "Current") &
        (payment_status["Owed"].astype(str) != "-")
    ]


    col1, col2, col3, col4 = st.columns(4)


    with col1:
        st.metric(
            "Payment Records",
            len(payments)
        )


    with col2:
        st.metric(
            "Students Paying",
            paid_students
        )


    with col3:
        st.metric(
            "Current Students Owing",
            len(outstanding)
        )


    with col4:
        st.metric(
            f"{latest_month} Received",
            f"£{latest_total:,.0f}"
        )


    st.divider()


    st.subheader("Student Payments")

    current_payment_view = student_payment_view[
        student_payment_view["student_id"].isin(current_ids)
    ]

    st.dataframe(
        current_payment_view,
        use_container_width=True
    )

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Current Members",
        len(students[students["status"] == "Current"])
    )

with col2:
    st.metric(
        "Tasters",
        len(students[students["status"] == "Taster"])
    )

with col3:
    st.metric(
        "Former Students",
        len(students[students["status"] == "Former"])
    )

    st.divider()

    st.caption("Student and payment overview")

    current_month = None
    for m in reversed(months):
        if m in tracker.columns:
            current_month = m
            break

    search = st.text_input("Search student")
    show_former = st.toggle("Show Former Students", value=False)

    filtered = tracker.copy()

    filtered["is_unpaid"] = filtered.apply(
        lambda r: current_month and r.get(current_month, 0) == 0,
        axis=1
    )

    if not show_former:
        filtered = filtered[filtered["status"] == "Current"]

    if search:
        filtered = filtered[
            filtered["full_name"].str.contains(search, case=False, na=False)
        ]

    filtered = filtered.sort_values(
        by=["is_unpaid", "full_name"],
        ascending=[False, True]
    )

    preferred_order = ["full_name", "status"] + months + ["total_paid", "student_id"]
    display_cols = [c for c in preferred_order if c in filtered.columns]

    filtered = filtered.loc[:, display_cols]

    def highlight_unpaid(row):
        is_unpaid = current_month and row.get(current_month, 0) == 0
        if is_unpaid:
            return ["background-color: #ffcccc; font-weight: bold"] * len(row)
        return [""] * len(row)

    st.dataframe(filtered.style.apply(highlight_unpaid, axis=1), use_container_width=True)
