from pathlib import Path


# -------------------------
# Application Paths
# -------------------------

DATA_ROOT = Path("/Users/stephenwoods/Documents/glaze")


STUDENT_REGISTER = (
    DATA_ROOT
    / "migration/source_registers/Register 25_26.xlsx"
)


PAYMENT_TRACKER = (
    DATA_ROOT
    / "data/raw/Payment_Tracker.csv"
)


# -------------------------
# Pricing Configuration
# -------------------------

# Regular membership pricing
# Values are monthly direct debit amounts

MEMBERSHIP_PRICES = {
    "Single Class": 35,
    "Dual Class": 60,
}


# Sibling pricing rules
# None means full membership price

SIBLING_PRICES = {
    "1st Child": None,
    "2nd Child": 30,
    "3rd+ Child": 25,
}


# -------------------------
# Enrolments
# -------------------------

# Default fee for term courses
# Can later be overridden per course

DEFAULT_ENROLMENT_FEE = 100


# -------------------------
# Optional Add-ons
# -------------------------

ADDON_PRICES = {
    "Showreel Package": 12,
    "2-Day Summer Film Shoot": 110,
    "Ultimate Summer Pass": 255,
}
