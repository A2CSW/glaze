def attendance_rate(register_df, student_id):
    r = register_df[register_df["student_id"] == student_id]

    if len(r) == 0:
        return 0

    return r["present"].mean()
