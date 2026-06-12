def payment_status(payments_df, student_id):
    s = payments_df[payments_df["student_id"] == student_id]

    if s.empty:
        return "NO RECORD"

    total = s["amount"].sum()

    return "PAID" if total >= 20 else "PARTIAL"
