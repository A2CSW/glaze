import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd

from core.data_loader import (
    load_all, save_students, save_contacts,
    save_medical, save_memberships
)
from config.settings import MEMBERSHIP_PRICES, SIBLING_PRICES

# =============================================
# PAGE CONFIG
# =============================================
st.set_page_config(page_title="Glaze", layout="wide")

# =============================================
# LOAD & PRE-PROCESS DATA
# =============================================
students, attendance, payments, medical, contacts, memberships, addons, enrolments = load_all()

# ---------------------------------------------
# CLEAN STUDENT DATA (SOURCE OF TRUTH ONLY)
# ---------------------------------------------
students["full_name"] = students["full_name"].astype(str).str.strip()

if "search_rule" not in students.columns:
    students["search_rule"] = ""
else:
    students["search_rule"] = students["search_rule"].fillna("")

# ---------------------------------------------
# CLEAN PAYMENT DATA
# ---------------------------------------------
payments = payments.dropna(subset=["student_id"]).copy()

months = ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"]

payments[months] = payments[months].apply(pd.to_numeric, errors="coerce").fillna(0)
payments["total_paid"] = payments[months].sum(axis=1)

# ---------------------------------------------
# MERGED VIEW (READ-ONLY DISPLAY ONLY)
# ---------------------------------------------
student_payment_view = students.merge(
    payments[["student_id"] + months + ["total_paid"]],
    on="student_id",
    how="left"
).fillna({"total_paid": 0})

# Data cleanup
payments = payments.dropna(subset=["student_id"]).copy()
students["full_name"] = students["full_name"].astype(str).str.strip()

months = ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"]

# Process payments
payments[months] = payments[months].apply(pd.to_numeric, errors="coerce").fillna(0)
payments["total_paid"] = payments[months].sum(axis=1)

# Create useful merged views
student_payment_view = students.merge(
    payments[["student_id"] + months + ["total_paid"]],
    on="student_id", how="left"
).fillna({"total_paid": 0})

tracker = students.copy()
for m in months:
    if m not in tracker.columns:
        tracker[m] = 0
tracker[months] = tracker[months].apply(pd.to_numeric, errors="coerce").fillna(0)
tracker["total_paid"] = tracker[months].sum(axis=1)
tracker["status"] = tracker.get("status", pd.Series("Current", index=tracker.index)).fillna("Current")

# =============================================
# UI - TABS
# =============================================
st.title("GLAZE")
st.caption("Guiding Light Admin Zone Ecosystem")

tab1, tab2, tab3 = st.tabs([
    "👩‍🎓 Students", 
    "📅 Classes", 
    "💰 Payments", 
])

# =============================================
# TAB 1: STUDENTS
# =============================================
with tab1:

    st.subheader("Students")


    # ====================== ADD NEW STUDENT ======================

    if "add_student_mode" not in st.session_state:
        st.session_state.add_student_mode = False


    if st.button(
        "➕ Add New Student",
        type="primary",
        use_container_width=True
    ):
        st.session_state.add_student_mode = True


    if st.session_state.add_student_mode:

        st.divider()
        st.subheader("Add New Student")


        col1, col2 = st.columns(2)


        with col1:

            st.write("**Student Information**")

            new_full_name = st.text_input(
                "Full Name",
                key="new_full_name"
            )

            new_dob = st.text_input(
                "Date of Birth",
                key="new_dob"
            )

            new_status = st.selectbox(
                "Status",
                ["Current", "Taster", "Former"],
                key="new_status"
            )


        with col2:

            st.write("**Medical & Permissions**")

            med_notes = st.text_area(
                "Medical Notes",
                key="new_med_notes"
            )

            med_consent = st.text_input(
                "Media Consent",
                key="new_media_consent"
            )


        st.divider()


        # ====================== CONTACTS ======================

        st.subheader("Contacts")

        colA, colB = st.columns(2)


        with colA:

            st.write("**Guardian 1**")

            g1_name = st.text_input(
                "Guardian 1 Name",
                key="new_g1_name"
            )

            g1_email = st.text_input(
                "Guardian 1 Email",
                key="new_g1_email"
            )

            g1_mobile = st.text_input(
                "Guardian 1 Mobile",
                key="new_g1_mobile"
            )


        with colB:

            st.write("**Guardian 2**")

            g2_name = st.text_input(
                "Guardian 2 Name",
                key="new_g2_name"
            )

            g2_email = st.text_input(
                "Guardian 2 Email",
                key="new_g2_email"
            )

            g2_mobile = st.text_input(
                "Guardian 2 Mobile",
                key="new_g2_mobile"
            )

            e_name = st.text_input(
                "Emergency Name",
                key="new_emergency_name"
            )

            e_mobile = st.text_input(
                "Emergency Mobile",
                key="new_emergency_mobile"
            )


        st.divider()


        # ====================== MEMBERSHIP ======================

        st.subheader("Membership")


        new_mem_type = st.selectbox(
            "Membership Type",
            list(MEMBERSHIP_PRICES.keys()),
            key="new_membership_type"
        )


        new_sibling = st.selectbox(
            "Sibling Position",
            [
                "1st Child",
                "2nd Child",
                "3rd+ Child"
            ],
            key="new_sibling_position"
        )


        monthly_fee = (
            MEMBERSHIP_PRICES.get(new_mem_type,0)
            if new_sibling == "1st Child"
            else SIBLING_PRICES.get(new_sibling,0)
        )


        st.info(f"Monthly Fee: £{monthly_fee}")


        # ====================== SAVE NEW STUDENT ======================

        if st.button(
            "💾 Create Student",
            type="primary",
            use_container_width=True
        ):


            # Generate next ID safely

            existing_numbers = (
                students["student_id"]
                .astype(str)
                .str.extract(r"(\d+)")
                [0]
                .dropna()
                .astype(int)
            )


            next_number = (
                existing_numbers.max() + 1
                if not existing_numbers.empty
                else 1
            )


            new_id = f"STU{next_number:04d}"


            # Students

            students.loc[len(students)] = {
                "student_id": new_id,
                "full_name": new_full_name,
                "dob": new_dob,
                "status": new_status
            }


            # Medical

            medical.loc[len(medical)] = {
                "student_id": new_id,
                "medical_notes": med_notes,
                "media_consent": med_consent
            }


            # Contacts

            contacts.loc[len(contacts)] = {

                "student_id": new_id,

                "guardian_1_name": g1_name,
                "guardian_1_email": g1_email,
                "guardian_1_mobile": g1_mobile,

                "guardian_2_name": g2_name,
                "guardian_2_email": g2_email,
                "guardian_2_mobile": g2_mobile,

                "emergency_name": e_name,
                "emergency_mobile": e_mobile
            }


            # Memberships

            memberships.loc[len(memberships)] = {

                "student_id": new_id,
                "membership_type": new_mem_type,
                "sibling_position": new_sibling
            }


            save_students(students)
            save_medical(medical)
            save_contacts(contacts)
            save_memberships(memberships)


            st.success(
                f"✅ Created {new_full_name} ({new_id})"
            )

            st.session_state.add_student_mode = False

            st.rerun()

    # --------------------- Individual Student Search ---------------------
    selected_student = st.selectbox(
        "Search & open student",
        options=students["full_name"].tolist(),
        index=None,
        placeholder="Type to search and select a student..."
    )

    if selected_student:
        student = students[students["full_name"] == selected_student].iloc[0]
        student_id = student["student_id"]

        st.divider()
        st.subheader(student["full_name"])

        # ==================== READ-ONLY DISPLAY ====================
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Student Details**")
            st.write("Name:", student["full_name"])
            st.write("Date of Birth:", student.get("dob", "—"))
            st.write("Status:", student.get("status", "Current"))

            # === CLASSES ATTENDED (from attendance_tracker) ===
            st.write("**Classes Attended**")
            student_classes = attendance[attendance["student_id"] == student_id]
            if not student_classes.empty:
                class_list = student_classes["classes"].dropna().unique().tolist()
                for cls in class_list:
                    st.write(f"• {cls}")
            else:
                st.write("No class records found")

        with col2:
            st.write("**Medical**")
            med_record = medical[medical["student_id"] == student_id]
            if not med_record.empty:
                m = med_record.iloc[0]
                st.write("Notes:", m.get("medical_notes", "—"))
                st.write("Media Consent:", m.get("media_consent", "—"))

            st.write("**Membership**")
            mem_record = memberships[memberships["student_id"] == student_id]
            if not mem_record.empty:
                mem = mem_record.iloc[0]
                st.write("Type:", mem.get("membership_type", "—"))
                st.write("Sibling Position:", mem.get("sibling_position", "—"))

        st.divider()

# ====================== EDIT MODE ======================
        edit_mode = st.toggle("✏️ Edit Student", value=False)

        if edit_mode:
            st.divider()
            st.subheader("Edit Student")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Student Information**")
                new_full_name = st.text_input("Full Name", value=student.get("full_name", ""))
                new_dob = st.text_input("Date of Birth", value=student.get("dob", ""))
                new_status = st.selectbox(
                    "Status",
                    ["Current", "Taster", "Former"],
                    index=["Current", "Taster", "Former"].index(student.get("status", "Current"))
                )

                # Classes Attended (read-only)
                st.write("**Classes Attended**")
                student_classes = attendance[attendance["student_id"] == student_id]
                if not student_classes.empty:
                    class_list = student_classes["classes"].dropna().unique().tolist()
                    st.write("• " + "\n• ".join(class_list))
                else:
                    st.write("No class records found")

            with col2:
                st.write("**Medical & Permissions**")
                med_record = medical[medical["student_id"] == student_id]
                med_notes = st.text_area(
                    "Medical Notes", 
                    value=med_record.iloc[0]["medical_notes"] if not med_record.empty else ""
                )
                med_consent = st.text_input(
                    "Media Consent", 
                    value=med_record.iloc[0].get("media_consent", "") if not med_record.empty else ""
                )

            st.divider()

            # ====================== CONTACTS ======================
            st.subheader("Contacts")
            contact_record = contacts[contacts["student_id"] == student_id]
            c = contact_record.iloc[0] if not contact_record.empty else {}

            colA, colB = st.columns(2)
            with colA:
                st.write("**Guardian 1**")

                g1_name = st.text_input(
                    "Guardian 1 Name",
                    value=c.get("guardian_1_name", "")
                )

                g1_email = st.text_input(
                    "Guardian 1 Email",
                    value=c.get("guardian_1_email", "")
                )

                g1_mobile = st.text_input(
                    "Guardian 1 Mobile",
                    value=str(c.get("guardian_1_mobile", "")).replace(".0", "")
                )

            with colB:
                st.write("**Guardian 2**")

                g2_name = st.text_input(
                    "Guardian 2 Name",
                    value=c.get("guardian_2_name", "")
                )

                g2_email = st.text_input(
                    "Guardian 2 Email",
                    value=c.get("guardian_2_email", "")
                )

                g2_mobile = st.text_input(
                    "Guardian 2 Mobile",
                    value=str(c.get("guardian_2_mobile", "")).replace(".0", "")
                )

                st.write("**Emergency Contact**")

                e1_name = st.text_input(
                    "Emergency Name",
                    value=c.get("emergency_name", "")
                )

                e1_mobile = st.text_input(
                    "Emergency Mobile",
                    value=str(c.get("emergency_mobile", "")).replace(".0", "")
                )
	
            st.divider()

            # ====================== MEMBERSHIP ======================
            st.subheader("Membership")
            mem_record = memberships[memberships["student_id"] == student_id]
            if not mem_record.empty:
                mem = mem_record.iloc[0]
                mem_type = st.selectbox("Membership Type", list(MEMBERSHIP_PRICES.keys()),
                                        index=list(MEMBERSHIP_PRICES.keys()).index(mem.get("membership_type", list(MEMBERSHIP_PRICES.keys())[0])))
                sibling_pos = st.selectbox("Sibling Position", ["1st Child", "2nd Child", "3rd+ Child"],
                                           index=["1st Child", "2nd Child", "3rd+ Child"].index(mem.get("sibling_position", "1st Child")))
                monthly_fee = MEMBERSHIP_PRICES.get(mem_type, 0) if sibling_pos == "1st Child" else SIBLING_PRICES.get(sibling_pos, 0)
                st.info(f"**Monthly Fee: £{monthly_fee}**")

            # ====================== SAVE BUTTON ======================
            if st.button("💾 Save All Student Changes", type="primary", use_container_width=True):
                # Update Students table
                students.loc[students["student_id"] == student_id, ["full_name", "dob", "status"]] = [new_full_name, new_dob, new_status]

                # Update Medical (safe)
                if not med_record.empty:
                    idx = med_record.index[0]
                    medical.loc[idx, ["medical_notes", "media_consent"]] = [med_notes, med_consent]

# Update Contacts - SAFEST METHOD
                if not contact_record.empty:
                    idx = contact_record.index[0]

                    # Force string types to prevent dtype errors
                    contacts["guardian_1_name"] = contacts["guardian_1_name"].astype(str)
                    contacts["guardian_1_email"] = contacts["guardian_1_email"].astype(str)
                    contacts["guardian_1_mobile"] = contacts["guardian_1_mobile"].astype(str)

                    contacts["guardian_2_name"] = contacts["guardian_2_name"].astype(str)
                    contacts["guardian_2_email"] = contacts["guardian_2_email"].astype(str)
                    contacts["guardian_2_mobile"] = contacts["guardian_2_mobile"].astype(str)

                    contacts["emergency_name"] = contacts["emergency_name"].astype(str)
                    contacts["emergency_mobile"] = contacts["emergency_mobile"].astype(str)


                    # Save Guardian 1 + Guardian 2
                    contacts.loc[idx, [
                        "guardian_1_name",
                        "guardian_1_email",
                        "guardian_1_mobile",
                        "guardian_2_name",
                        "guardian_2_email",
                        "guardian_2_mobile",
                        "emergency_name",
                        "emergency_mobile"
                    ]] = [
                        g1_name,
                        g1_email,
                        g1_mobile,
                        g2_name,
                        g2_email,
                        g2_mobile,
                        e1_name,
                        e1_mobile
                    ]

                # Update Membership
                if not mem_record.empty:
                    idx = mem_record.index[0]
                    memberships.loc[idx, ["membership_type", "sibling_position"]] = [mem_type, sibling_pos]

                # Save everything
                save_students(students)
                save_medical(medical)
                save_contacts(contacts)
                save_memberships(memberships)

                st.success(f"✅ All changes saved for **{new_full_name}**!")
                st.rerun()

    # =============================================
    # ALL STUDENTS LIST / STATUS MANAGEMENT
    # =============================================
    st.divider()
    st.subheader("All Students")

    colA, colB = st.columns([4, 1])

    with colA:

        st.caption("Filter students by status")

        status_filter = st.selectbox(
            "Status Filter",
            ["All", "Taster", "Current", "Former"],
            key="student_status_filter"
        )

        student_list = students.copy()

        # Add classes display
        def get_classes(student_id):
            records = attendance[
                attendance["student_id"] == student_id
            ]

            if not records.empty:
                return ", ".join(
                    records["classes"]
                    .dropna()
                    .unique()
                    .tolist()
                )

            return ""

        student_list["classes"] = (
            student_list["student_id"]
            .apply(get_classes)
        )


        if status_filter != "All":
            student_list = student_list[
                student_list["status"] == status_filter
            ]


        student_list = (
            student_list
            .sort_values("full_name")
            .reset_index(drop=True)
        )


        # Editable table
        edited_students = st.data_editor(
            student_list[
                [
                    "full_name",
                    "status",
                    "classes"
                ]
            ],
            use_container_width=True,
            hide_index=True,
            disabled=[
                "full_name",
                "classes"
            ],
            column_config={
                "full_name": st.column_config.TextColumn(
                    "Student Name"
                ),
                "status": st.column_config.SelectboxColumn(
                    "Status",
                    options=[
                        "Taster",
                        "Current",
                        "Former"
                    ]
                ),
                "classes": st.column_config.TextColumn(
                    "Classes"
                )
            },
            key="student_status_editor"
        )


    with colB:

        st.markdown("## Student Count")

        taster_count = (
            students["status"]
            .eq("Taster")
            .sum()
        )

        current_count = (
            students["status"]
            .eq("Current")
            .sum()
        )

        former_count = (
            students["status"]
            .eq("Former")
            .sum()
        )


        st.metric(
            "Tasters",
            f"+{taster_count}"
        )

        st.metric(
            "Current",
            f"+{current_count}"
        )

        st.metric(
            "Former",
            f"+{former_count}"
        )


        st.divider()


        if st.button(
            "💾 Save Changes",
            type="primary",
            use_container_width=True
        ):

            for index, row in edited_students.iterrows():

                student_name = row["full_name"]
                new_status = row["status"]

                students.loc[
                    students["full_name"] == student_name,
                    "status"
                ] = new_status


            save_students(students)

            st.success(
                "✅ Student statuses saved"
            )

            st.rerun()

# =============================================
# TAB 2: CLASSES
# =============================================
with tab2:
    st.subheader("📅 Classes Overview")
    st.caption("Students by actual classes attended")

    # Prepare data
    class_view = students.copy()

    if not attendance.empty and "classes" in attendance.columns:
        att_summary = (
            attendance.groupby("student_id")["classes"]
            .agg(lambda x: ", ".join(sorted(x.dropna().unique())))
            .reset_index(name="classes")
        )
        class_view = class_view.merge(att_summary, on="student_id", how="left")
    else:
        class_view["classes"] = "No class data"

    # Calculate Age
    if "dob" in class_view.columns:
        class_view["dob"] = pd.to_datetime(class_view["dob"], errors="coerce")
        class_view["Age"] = (pd.Timestamp.today() - class_view["dob"]).dt.days // 365

    # Unique classes for dropdown
    all_classes = []
    if "classes" in class_view.columns:
        all_classes = sorted(set(
            cls.strip() 
            for cell in class_view["classes"].dropna() 
            for cls in str(cell).split(",") 
            if cls.strip()
        ))

    # ==================== FILTERS ====================
    st.write("**Filters**")
    col1, col2, col3, col4 = st.columns([2, 2, 2, 2])

    with col1:
        status_filter = st.multiselect("Status", ["Current", "Taster", "Former"], default=["Current"])
    with col2:
        selected_classes = st.multiselect("Filter by Class", options=all_classes, placeholder="Select classes")
    with col3:
        cohort_filter = st.selectbox("Filter by Cohort", 
                                   ["All", "Littlies", "Middlies", "Oldies"], index=0)
    with col4:
        membership_filter = st.selectbox("Membership Type", 
                                       ["All", "Member", "Enrolled"], index=0)
        age_min, age_max = st.slider("Age Range", 3, 18, (5, 15))

    # Apply filters
    filtered = class_view.copy()

    if status_filter:
        filtered = filtered[filtered["status"].isin(status_filter)]
    if selected_classes:
        mask = filtered["classes"].astype(str).apply(
            lambda x: any(cls in x for cls in selected_classes)
        )
        filtered = filtered[mask]
    if cohort_filter != "All":
        filtered = filtered[filtered["cohort"].str.contains(cohort_filter, case=False, na=False)]
    if membership_filter != "All":
        filtered = filtered[filtered["membership_type"].str.contains(membership_filter, case=False, na=False)]
    if "Age" in filtered.columns:
        filtered = filtered[(filtered["Age"] >= age_min) & (filtered["Age"] <= age_max)]

    filtered = filtered.sort_values(by="full_name")

    # ==================== DISPLAY ====================
    display_cols = ["full_name", "status", "Age", "cohort", "membership_type", "classes"]

    st.dataframe(
        filtered[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "full_name": st.column_config.TextColumn("Student Name", width="large"),
            "status": st.column_config.TextColumn("Status"),
            "Age": st.column_config.NumberColumn("Age"),
            "cohort": st.column_config.TextColumn("Cohort"),
            "membership_type": st.column_config.TextColumn("Membership"),
            "classes": st.column_config.TextColumn("Classes Attended", width="medium"),
        }
    )

    st.caption(f"**Showing {len(filtered)} students**")

    # ==================== EXPORT BUTTONS ====================
    st.divider()
    col_exp1, col_exp2 = st.columns(2)

    with col_exp1:
        if st.button("📥 Export Current Filtered List to CSV", use_container_width=True):
            csv = filtered[display_cols].to_csv(index=False)
            st.download_button(
                label="⬇️ Download CSV Now",
                data=csv,
                file_name=f"glaze_classes_filtered_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                use_container_width=True
            )

    with col_exp2:
        if st.button("📥 Export ALL Students to CSV", use_container_width=True):
            all_csv = class_view[display_cols].to_csv(index=False)
            st.download_button(
                label="⬇️ Download Full List CSV",
                data=all_csv,
                file_name=f"glaze_all_students_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                use_container_width=True
            )

# =============================================
# TAB 3: PAYMENTS MATCHING SYSTEM
# =============================================
with tab3:

    st.subheader("🏦 Bank Statement Import & Reconciliation")
    st.caption("Controlled workflow: rules → upload → preview → match → approval → unmatched → reactivation → unknown income")

    # =============================================
    # 1. SEARCH RULES EDITOR (TOGGLE)
    # =============================================

    if "show_search_rules" not in st.session_state:
        st.session_state["show_search_rules"] = False

    if st.button(
        "🔍 Search Rules Editor",
        type="primary"
    ):
        st.session_state["show_search_rules"] = (
            not st.session_state["show_search_rules"]
        )

    if st.session_state["show_search_rules"]:

        st.subheader("1. Search Rules Editor")

        # -------------------------------------------------
        # LOAD TRUTH SOURCE
        # -------------------------------------------------

        students, attendance, payments, medical, contacts, memberships, addons, enrolments = load_all()

        # Ensure search_rule exists
        if "search_rule" not in students.columns:
            students["search_rule"] = ""

        students["search_rule"] = (
            students["search_rule"]
            .fillna("")
            .astype(str)
        )

        # -------------------------------------------------
        # CREATE TEMPORARY EDITOR COPY
        # -------------------------------------------------

        rule_df = students.loc[
            students["status"] == "Current",
            ["full_name", "search_rule"]
        ].copy()


        # -------------------------------------------------
        # EDITOR
        # -------------------------------------------------

        edited_rules = st.data_editor(
            rule_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "full_name": st.column_config.TextColumn(
                    "Student",
                    disabled=True
                ),
                "search_rule": st.column_config.TextColumn(
                    "Search Rule / Keyword"
                )
            },
            key="search_rules_editor"
        )


        # -------------------------------------------------
        # SAVE BACK TO TRUTH SOURCE
        # -------------------------------------------------

        if st.button("💾 Save Search Rules"):

            students.loc[
                students["status"] == "Current",
                "search_rule"
            ] = edited_rules["search_rule"].values


            save_students(students)

            st.success(
                "Search rules saved"
            )

            st.rerun()

    st.divider()

    # =============================================
    # 2. BANK UPLOADER
    # =============================================

    st.subheader("2. Bank Statement Upload")

    uploaded_file = st.file_uploader(
        "Upload CSV / Excel",
        type=["csv", "xls", "xlsx"]
    )

    if uploaded_file is not None:

        # Load file
        if uploaded_file.name.endswith(("xls", "xlsx")):
            bank_df = pd.read_excel(uploaded_file)
        else:
            bank_df = pd.read_csv(uploaded_file)

        # =============================================
        # NORMALISE BANK SCHEMA (CRITICAL FIX)
        # =============================================

        bank_df.columns = bank_df.columns.str.strip()

        # Fixed schema column name (from bank export spec)
        desc_col = "Transaction Description"

        # Persist to session state
        st.session_state["bank_df"] = bank_df
        st.session_state["desc_col"] = desc_col

        st.success(f"Loaded {len(bank_df)} transactions")

    st.divider()

    # =============================================
    # 3. BANK PREVIEW (TOGGLE SCROLL VIEW)
    # =============================================

    if st.button("👁 Preview Bank Transactions"):

        if "bank_df" in st.session_state:

            st.subheader("Bank Transaction Preview")

            st.dataframe(
                st.session_state["bank_df"],
                use_container_width=True,
                height=500
            )

        else:

            st.warning("Upload a bank file first")


    st.divider()

    # =============================================
    # 4. RUN MATCHING (MATCHED CURRENT STUDENTS ONLY)
    # =============================================

    if "show_matching" not in st.session_state:
        st.session_state["show_matching"] = False

    if "matched_rows" not in st.session_state:
        st.session_state["matched_rows"] = None


    if st.button("▶ Run Matching"):

        st.session_state["show_matching"] = True


    # Load fresh truth source every run
    students, attendance, payments, medical, contacts, memberships, addons, enrolments = load_all()


    current_students = students[
        students["status"] == "Current"
    ].copy()


    if st.session_state["show_matching"]:

        st.subheader(
            "4. Run Matching (Matched Current Students)"
        )


        # -------------------------------------------------
        # LOAD BANK DATA
        # -------------------------------------------------

        bank_df = st.session_state.get(
            "bank_df",
            pd.DataFrame()
        )


        if bank_df.empty:

            st.warning(
                "No bank file uploaded"
            )

            st.stop()


        # -------------------------------------------------
        # FIXED BANK SCHEMA
        # -------------------------------------------------

        desc_col = "Transaction Description"

        bank_df[desc_col] = (
            bank_df[desc_col]
            .astype(str)
            .str.upper()
        )


        matched_rows = []


        # -------------------------------------------------
        # STRICT SEARCH RULE MATCHING ONLY
        # -------------------------------------------------

        for _, student in current_students.iterrows():

            rule = str(
                student.get("search_rule", "")
            ).strip().upper()


            if not rule:
                continue


            match_row = None


            for _, bank_row in bank_df.iterrows():

                desc = str(
                    bank_row.get(desc_col, "")
                ).upper()


                if rule in desc:

                    match_row = bank_row
                    break



            if match_row is not None:

                matched_rows.append({

                    "Student":
                        student["full_name"],

                    "Search Key":
                        rule,

                    "Bank Entry":
                        match_row.get(
                            desc_col,
                            ""
                        ),

                    "Amount":
                        match_row.get(
                            "Credit Amount",
                            0
                        ),

                    "Approve":
                        True
                })



        matched_df = pd.DataFrame(
            matched_rows
        )


        # -------------------------------------------------
        # COUNTERS
        # -------------------------------------------------

        matched_count = len(matched_df)

        total_current = len(
            current_students
        )


        st.markdown(
            f"""
            **Current Students:** {total_current}

            **Matched:** {matched_count}
            """
        )


        # -------------------------------------------------
        # MATCHED REVIEW TABLE ONLY
        # -------------------------------------------------

        if not matched_df.empty:


            edited = st.data_editor(
                matched_df,
                use_container_width=True,
                hide_index=True,
                column_config={

                    "Approve":
                        st.column_config.CheckboxColumn(
                            "Approve"
                        )
                }
            )


            # -------------------------------------------------
            # APPROVE BUTTON
            # -------------------------------------------------

            if st.button(
                "✔ Approve Matching"
            ):


                st.session_state[
                    "approved_matches"
                ] = edited[
                    edited["Approve"] == True
                ]


                st.session_state[
                    "show_matching"
                ] = False


                st.success(
                    "Matching approved"
                )

                st.rerun()

        else:

            st.info(
                "No matched current students found"
            )

    # =============================================
    # 5. REMAINING UNMATCHED CURRENT STUDENTS
    # =============================================


    if "owing_list" not in st.session_state:

        st.session_state["owing_list"] = pd.DataFrame()



    if "match_other_students" not in st.session_state:

        st.session_state["match_other_students"] = pd.DataFrame()



    # -------------------------------------------------
    # ONLY RUN AFTER MATCHING APPROVAL
    # -------------------------------------------------

    if "approved_matches" in st.session_state:


        # Load fresh truth source

        students, attendance, payments, medical, contacts, memberships, addons, enrolments = load_all()



        # Current students only

        current_students = students[
            students["status"] == "Current"
        ].copy()



        # Names already matched

        matched_names = st.session_state[
            "approved_matches"
        ]["Student"].tolist()



        # Remaining current students

        unmatched_students = current_students[
            ~current_students["full_name"].isin(matched_names)
        ].copy()



        if not unmatched_students.empty:


            st.divider()


            st.subheader(
                "5. Remaining Unmatched"
            )



            # -------------------------------------------------
            # ACTION COLUMN
            # -------------------------------------------------

            unmatched_students["Action"] = "Owing"



            edited_unmatched = st.data_editor(

                unmatched_students[
                    [
                        "full_name",
                        "search_rule",
                        "Action"
                    ]
                ],

                use_container_width=True,

                hide_index=True,

                column_config={


                    "full_name":

                        st.column_config.TextColumn(
                            "Student",
                            disabled=True
                        ),



                    "search_rule":

                        st.column_config.TextColumn(
                            "Search Rule",
                            disabled=True
                        ),



                    "Action":

                        st.column_config.SelectboxColumn(

                            "Action",

                            options=[

                                "Former",

                                "Owing",

                                "Match Other"

                            ]

                        )
                }

            )



            # -------------------------------------------------
            # PROCESS UNMATCHED
            # -------------------------------------------------

            if st.button(
                "✔ Process"
            ):


                owing_rows = []

                match_other_rows = []



                for _, row in edited_unmatched.iterrows():



                    # -----------------------------------------
                    # FORMER
                    # -----------------------------------------

                    if row["Action"] == "Former":


                        students.loc[

                            students["full_name"]
                            == row["full_name"],

                            "status"

                        ] = "Former"




                    # -----------------------------------------
                    # OWING
                    # -----------------------------------------

                    elif row["Action"] == "Owing":


                        owing_rows.append(

                            {

                                "Student":
                                    row["full_name"],

                                "Search Rule":
                                    row["search_rule"],

                                "Status":
                                    "Open"

                            }

                        )




                    # -----------------------------------------
                    # MATCH OTHER
                    # -----------------------------------------

                    elif row["Action"] == "Match Other":


                        match_other_rows.append(

                            row

                        )



                # Save former changes

                save_students(
                    students
                )



                # Store outstanding owing

                if owing_rows:

                    new_owing = pd.DataFrame(
                        owing_rows
                    )


                    st.session_state[
                        "owing_list"
                    ] = pd.concat(

                        [

                            st.session_state[
                                "owing_list"
                            ],

                            new_owing

                        ],

                        ignore_index=True

                    )



                # Store manual matches

                st.session_state[
                    "match_other_students"
                ] = pd.DataFrame(
                    match_other_rows
                )



                st.success(
                    "Unmatched students processed"
                )

                st.rerun()



            # -------------------------------------------------
            # OUTSTANDING OWING VIEW
            # -------------------------------------------------

            if not st.session_state[
                "owing_list"
            ].empty:


                st.divider()


                st.subheader(
                    "Outstanding Owing"
                )


                owing_edited = st.data_editor(

                    st.session_state[
                        "owing_list"
                    ],

                    use_container_width=True,

                    hide_index=True,

                    column_config={

                        "Status":

                            st.column_config.SelectboxColumn(

                                "Status",

                                options=[

                                    "Open",

                                    "Cleared",

                                    "Former"

                                ]

                            )
                    }

                )



                st.session_state[
                    "owing_list"
                ] = owing_edited



                # Export current owing list

                st.download_button(

                    "⬇ Export Owing",

                    owing_edited.to_csv(
                        index=False
                    ),

                    file_name=
                    "outstanding_owing.csv",

                    mime="text/csv"

                )

    # =============================================
    # 6. MATCH OTHER (MANUAL RECONCILIATION)
    # =============================================


    if "match_other_students" not in st.session_state:

        st.session_state["match_other_students"] = pd.DataFrame()



    if "match_other_students" in st.session_state:

        match_other_df = st.session_state["match_other_students"]



        if not match_other_df.empty:


            st.divider()

            st.subheader("6. Match Other (Manual Allocation)")



            # -------------------------------------------------
            # LOAD BANK DATA
            # -------------------------------------------------

            bank_df = st.session_state.get("bank_df", pd.DataFrame())



            if bank_df.empty:

                st.warning("No bank data available")

                st.stop()



            # Income only (credit transactions)

            bank_df = bank_df.copy()

            bank_df = bank_df[
                bank_df["Credit Amount"].fillna(0) > 0
            ]



            bank_df["Transaction Description"] = (
                bank_df["Transaction Description"]
                .astype(str)
                .str.upper()
            )



            # -------------------------------------------------
            # BUILD MATCH PANEL
            # -------------------------------------------------

            match_panel = pd.DataFrame({


                "Bank Transaction":
                    bank_df["Transaction Description"],


                "Amount":
                    bank_df["Credit Amount"],


                "Student": "",


                "New Search Rule": ""

            })



            # -------------------------------------------------
            # DATA EDITOR
            # -------------------------------------------------

            edited_match = st.data_editor(

                match_panel,

                use_container_width=True,

                hide_index=True,

                column_config={


                    "Student":

                        st.column_config.SelectboxColumn(

                            "Student",

                            options=match_other_df["full_name"].tolist()

                        )

                }

            )



            # -------------------------------------------------
            # PROCESS MATCH OTHER
            # -------------------------------------------------

            if st.button("✔ Process Manual Matches"):



                students, attendance, payments, medical, contacts, memberships, addons, enrolments = load_all()



                for _, row in edited_match.iterrows():


                    student_name = row["Student"]

                    new_rule = str(row["New Search Rule"]).strip()



                    # -----------------------------------------
                    # SAVE NEW SEARCH RULE (IF PROVIDED)
                    # -----------------------------------------

                    if new_rule and student_name:


                        students.loc[

                            students["full_name"] == student_name,

                            "search_rule"

                        ] = new_rule




                    # -----------------------------------------
                    # HERE YOU WOULD ALSO LINK PAYMENT ↔ STUDENT
                    # (future payments table update step)
                    # -----------------------------------------



                save_students(students)



                st.success("Manual matches saved")

                st.rerun()
