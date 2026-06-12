import pandas as pd

def load_data():
    students = pd.read_csv("data/students.csv")
    payments = pd.read_csv("data/payments.csv")
    register = pd.read_csv("data/register.csv")

    return students, payments, register
