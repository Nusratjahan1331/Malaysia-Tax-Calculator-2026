"""functions.py - helper functions for the Malaysian personal income tax program (YA 2026)."""

import os
import pandas as pd

USERS_FILE = "users.csv"
RECORDS_FILE = "tax_records.csv"
YEAR_OF_ASSESSMENT = 2026
REBATE_AMOUNT = 400.00
REBATE_LIMIT = 35000.00

USER_COLUMNS = ["User ID", "IC Number"]
RECORD_COLUMNS = [
    "User ID", "Test Case ID", "Year of Assessment", "Annual Income",
    "Total Tax Relief", "Chargeable Income", "Tax Before Rebate",
    "Tax Rebate", "Final Tax Payable",
]

# (upper limit of band, rate). Each rate applies only to the slice within its band.
TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]


# ---------------------------------------------------------------- validation
def validate_user_id(user_id):
    """User ID: 3-20 characters, letters/digits/underscore only."""
    return 3 <= len(user_id) <= 20 and user_id.replace("_", "").isalnum()


def validate_ic(ic_number):
    """IC number must be exactly 12 digits."""
    return len(ic_number) == 12 and ic_number.isdigit()


def validate_amount(text):
    """Return a non-negative float from text, or None if invalid."""
    try:
        value = float(text.replace(",", "").strip())
    except (ValueError, AttributeError):
        return None
    if value != value or value in (float("inf"), float("-inf")) or value < 0:
        return None
    return value


def get_amount(prompt):
    """Keep asking until the user enters a valid non-negative amount."""
    while True:
        value = validate_amount(input(prompt))
        if value is None:
            print("Invalid amount. Please enter a number that is 0 or more.")
        else:
            return value


#  csv helpers
def load_users():
    """Load registered users as a list of dictionaries. Missing/empty file -> []."""
    if not os.path.exists(USERS_FILE):
        return []
    try:
        df = pd.read_csv(USERS_FILE, dtype=str)
    except (pd.errors.EmptyDataError, OSError):
        return []
    return df.fillna("").to_dict("records")


def user_exists(user_id):
    return any(u["User ID"].lower() == user_id.lower() for u in load_users())


def register_user(user_id, ic_number):
    """Register a new user. Returns (success, message)."""
    if not validate_user_id(user_id):
        return False, "User ID must be 3-20 characters (letters, digits, underscore)."
    if not validate_ic(ic_number):
        return False, "IC number must be exactly 12 digits."
    if user_exists(user_id):
        return False, "That User ID is already registered."
    users = load_users()
    users.append({"User ID": user_id, "IC Number": ic_number})
    try:
        pd.DataFrame(users, columns=USER_COLUMNS).to_csv(USERS_FILE, index=False)
    except OSError as err:
        return False, f"Could not save user: {err}"
    return True, "Registration successful. Your password is the last 4 digits of your IC."


def authenticate_user(user_id, password):
    """Password = last four digits of the registered IC number."""
    for user in load_users():
        if user["User ID"].lower() == user_id.lower():
            return password == user["IC Number"][-4:]
    return False


# tax logic
def calculate_chargeable_income(annual_income, total_relief):
    return max(0.0, annual_income - total_relief)


def calculate_tax_before_rebate(chargeable_income):
    """Progressive tax: each rate is applied only to income within its band."""
    tax = 0.0
    lower = 0.0
    for upper, rate in TAX_BANDS:
        if chargeable_income <= lower:
            break
        taxable_in_band = min(chargeable_income, upper) - lower
        tax += taxable_in_band * rate
        lower = upper
    return round(tax, 2)


def calculate_rebate(chargeable_income, tax_before_rebate):
    """RM400 rebate if chargeable income <= RM35,000; cannot exceed the tax."""
    if chargeable_income <= REBATE_LIMIT:
        return round(min(REBATE_AMOUNT, tax_before_rebate), 2)
    return 0.0


def calculate_tax(annual_income, total_relief):
    """Return the results as a list: [chargeable, tax before rebate, rebate, final]."""
    chargeable = round(calculate_chargeable_income(annual_income, total_relief), 2)
    before = calculate_tax_before_rebate(chargeable)
    rebate = calculate_rebate(chargeable, before)
    final = round(max(0.0, before - rebate), 2)
    return [chargeable, before, rebate, final]


#record management
def build_record(user_id, test_case_id, annual_income, total_relief, results):
    """Turn collected data (a list) into a dictionary with meaningful keys."""
    values = [user_id, test_case_id, YEAR_OF_ASSESSMENT, annual_income,
              total_relief] + results
    return dict(zip(RECORD_COLUMNS, values))


def save_record(record):
    """Append one record to tax_records.csv, preserving earlier records."""
    records = load_records_as_list()
    records.append(record)
    try:
        pd.DataFrame(records, columns=RECORD_COLUMNS).to_csv(RECORDS_FILE, index=False)
    except OSError as err:
        return False, f"Could not save record: {err}"
    return True, "Record saved."


def load_records_as_list():
    """Load all saved records as a list of dictionaries. Missing/empty file -> []."""
    if not os.path.exists(RECORDS_FILE):
        return []
    try:
        df = pd.read_csv(RECORDS_FILE, dtype={"User ID": str, "Test Case ID": str})
    except (pd.errors.EmptyDataError, OSError):
        return []
    return df.fillna("").to_dict("records")


def get_user_records(user_id):
    return [r for r in load_records_as_list()
            if str(r["User ID"]).lower() == user_id.lower()]


def format_results(record):
    """Return a printable summary of one record."""
    lines = [
        f"User ID            : {record['User ID']}",
        f"Test Case ID       : {record['Test Case ID']}",
        f"Year of Assessment : {record['Year of Assessment']}",
        f"Annual Income      : RM{float(record['Annual Income']):,.2f}",
        f"Total Tax Relief   : RM{float(record['Total Tax Relief']):,.2f}",
        f"Chargeable Income  : RM{float(record['Chargeable Income']):,.2f}",
        f"Tax Before Rebate  : RM{float(record['Tax Before Rebate']):,.2f}",
        f"Tax Rebate         : RM{float(record['Tax Rebate']):,.2f}",
        f"Final Tax Payable  : RM{float(record['Final Tax Payable']):,.2f}",
    ]
    return "\n".join(lines)


TEST_CASE_IDS = ["T01", "T02", "T03", "T04", "T05"]

# Test cases from the assignment: [test case ID, annual income, total tax relief]
TEST_CASES = [
    ["T01", 9000, 9000],
    ["T02", 40000, 9000],
    ["T03", 65000, 14000],
    ["T04", 120000, 18000],
    ["T05", 83000, 12000],
]


def run_test_cases(user_id):
    """Calculate the five test cases and return them as a list of record dictionaries.

    The total tax relief is used as given (no extra RM9,000 deducted).
    """
    records = []
    for test_id, income, relief in TEST_CASES:
        results = calculate_tax(income, relief)
        records.append(build_record(user_id, test_id, income, relief, results))
    return records


def save_test_cases(user_id):
    """Save the five test cases, replacing any earlier copy for the same user.

    Other saved records are preserved. Returns (success, message).
    """
    existing = [
        r for r in load_records_as_list()
        if not (str(r["User ID"]).lower() == user_id.lower()
                and str(r["Test Case ID"]) in TEST_CASE_IDS)
    ]
    all_records = existing + run_test_cases(user_id)
    try:
        pd.DataFrame(all_records, columns=RECORD_COLUMNS).to_csv(RECORDS_FILE, index=False)
    except OSError as err:
        return False, f"Could not save test cases: {err}"
    return True, "Five test cases saved to tax_records.csv."


def display_records(records):
    """Print a list of record dictionaries as a table using pandas."""
    if not records:
        print("No saved tax records found.")
        return
    df = pd.DataFrame(records, columns=RECORD_COLUMNS)
    money = RECORD_COLUMNS[3:]
    for col in money:
        df[col] = df[col].astype(float).map("{:,.2f}".format)
    print(df.to_string(index=False))

if __name__ == "__main__":
    display_records(run_test_cases("student01"))
        
