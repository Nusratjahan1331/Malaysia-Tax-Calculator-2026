"""main.py - Malaysian personal income tax calculator (YA 2026)."""

import getpass
import functions as fn


def register():
    print("\n--- Register ---")
    user_id = input("Choose a User ID: ").strip()
    ic = input("Enter your 12-digit IC number: ").strip()
    ok, message = fn.register_user(user_id, ic)
    print(message)


def login():
    """Return the User ID on success, otherwise None (max 3 attempts)."""
    print("\n--- Login ---")
    for attempt in range(3):
        user_id = input("User ID: ").strip()
        password = getpass.getpass("Password (last 4 digits of IC): ").strip()
        if fn.authenticate_user(user_id, password):
            print(f"Welcome, {user_id}!")
            return user_id
        print(f"Invalid User ID or password. Attempts left: {2 - attempt}")
    return None


def calculate_and_save(user_id):
    print("\n--- Tax Calculation (YA 2026) ---")
    test_case = input("Test Case ID (T01-T05), or press Enter if not a test case: ").strip()
    if test_case == "":
        test_case = "N/A"
    elif test_case.upper() not in fn.TEST_CASE_IDS:
        print("Invalid test case ID. Use T01 to T05, or leave blank.")
        return
    else:
        test_case = test_case.upper()

    annual_income = fn.get_amount("Annual income (RM): ")
    total_relief = fn.get_amount("Total eligible tax relief (RM, incl. RM9,000 individual relief): ")

    results = fn.calculate_tax(annual_income, total_relief)
    record = fn.build_record(user_id, test_case, annual_income, total_relief, results)

    print("\n--- Result ---")
    print(fn.format_results(record))

    if input("\nSave this record? (y/n): ").strip().lower() == "y":
        ok, message = fn.save_record(record)
        print(message)


def view_records(user_id):
    print("\n1. My records\n2. All records (including test cases)")
    choice = input("Choose: ").strip()
    if choice == "1":
        fn.display_records(fn.get_user_records(user_id))
    elif choice == "2":
        fn.display_records(fn.load_records_as_list())
    else:
        print("Invalid choice.")


def run_test_cases(user_id):
    """Calculate, save and display the five assignment test cases."""
    ok, message = fn.save_test_cases(user_id)
    print(message)
    if ok:
        fn.display_records(fn.run_test_cases(user_id))


def tax_menu(user_id):
    while True:
        print("\n=== Tax Menu ===")
        print("1. Calculate income tax")
        print("2. View saved records")
        print("3. Run and save the five test cases (T01-T05)")
        print("4. Logout")
        choice = input("Choose: ").strip()
        if choice == "1":
            calculate_and_save(user_id)
        elif choice == "2":
            view_records(user_id)
        elif choice == "3":
            run_test_cases(user_id)
        elif choice == "4":
            print("Logged out.")
            break
        else:
            print("Invalid choice. Enter 1 to 4.")


def main():
    while True:
        print("\n=== Malaysian Income Tax Calculator (YA 2026) ===")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            register()
        elif choice == "2":
            user_id = login()
            if user_id:
                tax_menu(user_id)
            else:
                print("Too many failed attempts.")
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Enter 1, 2 or 3.")


if __name__ == "__main__":
    main()
