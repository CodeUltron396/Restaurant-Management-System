"""
admin.py
Module for Administrator operations in the Restaurant Management System.
Functionalities:
1. Manage staff - Manager, Chef (Add, Edit, Delete, List)
2. View sales report based on month, chef, and overall metrics
3. View feedback sent by customers
4. Update own profile
"""

from collections import defaultdict
from datetime import datetime
from constants import (
    USERS_FILE,
    ORDERS_FILE,
    FEEDBACK_FILE,
    ROLE_MANAGER,
    ROLE_CHEF,
    STAFF_ROLES,
    STATUS_COMPLETED,
    CURRENCY_SYMBOL
)
from data_manager import read_records, write_records, append_record, get_next_id
from validation import (
    validate_non_empty,
    validate_email,
    validate_phone,
    validate_password,
    validate_role,
    sanitize_input
)
from auth import update_own_profile


def list_staff_members() -> list[list[str]]:
    """
    Retrieves and displays all staff members (Managers and Chefs) registered in users.txt.

    Assumptions:
    - Staff members are identified by having role equal to 'Manager' or 'Chef'.
    - Returns a list of staff record rows.
    """
    users = read_records(USERS_FILE)
    staff = [u for u in users if len(u) >= 7 and u[4] in STAFF_ROLES]

    print("\n" + "=" * 80)
    print("                      REGISTERED RESTAURANT STAFF")
    print("=" * 80)
    print(f"{'ID':<8} {'ROLE':<10} {'USERNAME':<16} {'FULL NAME':<24} {'PHONE':<15}")
    print("-" * 80)
    if not staff:
        print("No staff records found.")
    else:
        for s in staff:
            print(f"{s[0]:<8} {s[4]:<10} {s[1]:<16} {s[5]:<24} {s[6]:<15}")
    print("-" * 80)
    return staff


def add_staff_member() -> bool:
    """
    Adds a new Manager or Chef to the restaurant staff.

    Assumptions:
    - Only Manager or Chef roles can be created through this function.
    - Username and email must be globally unique across users.txt.
    """
    print("\n--- Add New Staff Member ---")
    print(f"Permitted Roles: {', '.join(STAFF_ROLES)}")
    role = sanitize_input(input("Select Role (Manager/Chef): ")).title()
    if not validate_role(role, staff_only=True):
        return False

    username = sanitize_input(input("Enter Username: "))
    if not validate_non_empty(username, "Username"):
        return False

    # Check unique username
    existing_users = read_records(USERS_FILE)
    for u in existing_users:
        if len(u) >= 2 and u[1].lower() == username.lower():
            print("Error: Username is already in use.")
            return False

    email = sanitize_input(input("Enter Email: "))
    if not validate_email(email):
        return False

    for u in existing_users:
        if len(u) >= 3 and u[2].lower() == email.lower():
            print("Error: Email is already registered.")
            return False

    password = input("Enter Initial Password: ").strip()
    if not validate_password(password):
        return False

    full_name = sanitize_input(input("Enter Full Name: "))
    if not validate_non_empty(full_name, "Full Name"):
        return False

    phone = sanitize_input(input("Enter Contact Phone: "))
    if not validate_phone(phone):
        return False

    new_id = get_next_id(USERS_FILE, "U")
    new_staff_record = [new_id, username, email, password, role, full_name, phone]

    if append_record(USERS_FILE, new_staff_record):
        print(f"\nSuccess: Staff member '{full_name}' added as {role} (ID: {new_id}).")
        return True
    return False


def edit_staff_member() -> bool:
    """
    Modifies details of an existing staff member (Manager or Chef).

    Assumptions:
    - Administrator provides the valid User ID of an existing staff member.
    - Leaving a field blank preserves the current value.
    - Role can only be switched between Manager and Chef.
    """
    staff = list_staff_members()
    if not staff:
        return False

    target_id = sanitize_input(input("\nEnter Staff ID to edit: ")).upper()
    all_users = read_records(USERS_FILE)
    target_idx = -1

    for idx, u in enumerate(all_users):
        if len(u) >= 7 and u[0] == target_id:
            if u[4] not in STAFF_ROLES:
                print("Error: Selected user is not a staff member (cannot edit Customer or Admin here).")
                return False
            target_idx = idx
            break

    if target_idx == -1:
        print("Error: Staff ID not found.")
        return False

    current = all_users[target_idx]
    print(f"\nEditing: {current[5]} ({current[4]})")
    print("Press ENTER to keep the current value.\n")

    new_name = sanitize_input(input(f"Full Name [{current[5]}]: ")) or current[5]
    
    new_email = sanitize_input(input(f"Email [{current[2]}]: ")) or current[2]
    if new_email != current[2] and not validate_email(new_email):
        return False

    new_phone = sanitize_input(input(f"Phone [{current[6]}]: ")) or current[6]
    if new_phone != current[6] and not validate_phone(new_phone):
        return False

    new_role = sanitize_input(input(f"Role ({', '.join(STAFF_ROLES)}) [{current[4]}]: ")).title() or current[4]
    if not validate_role(new_role, staff_only=True):
        return False

    new_pwd = input("New Password (leave blank to keep current): ").strip() or current[3]
    if new_pwd != current[3] and not validate_password(new_pwd):
        return False

    all_users[target_idx] = [current[0], current[1], new_email, new_pwd, new_role, new_name, new_phone]
    if write_records(USERS_FILE, all_users):
        print(f"\nSuccess: Staff member '{current[0]}' updated.")
        return True
    return False


def delete_staff_member() -> bool:
    """
    Deletes a staff member from users.txt.

    Assumptions:
    - Only Manager or Chef records can be deleted using this function.
    - Administrator confirms deletion explicitly with 'YES'.
    """
    staff = list_staff_members()
    if not staff:
        return False

    target_id = sanitize_input(input("\nEnter Staff ID to delete: ")).upper()
    all_users = read_records(USERS_FILE)
    target_user = None

    for u in all_users:
        if len(u) >= 7 and u[0] == target_id:
            if u[4] not in STAFF_ROLES:
                print("Error: Can only delete staff members (Manager or Chef).")
                return False
            target_user = u
            break

    if not target_user:
        print("Error: Staff ID not found.")
        return False

    confirm = input(f"Confirm deletion of {target_user[5]} ({target_user[4]})? Type 'YES': ").strip()
    if confirm != "YES":
        print("Deletion cancelled.")
        return False

    filtered_users = [u for u in all_users if u[0] != target_id]
    if write_records(USERS_FILE, filtered_users):
        print(f"Success: Staff member {target_id} has been removed.")
        return True
    return False


def view_sales_reports() -> None:
    """
    Generates and displays sales reports aggregated by month and by chef.

    Assumptions:
    - Orders are retrieved from orders.txt.
    - Format: [order_id, customer_id, customer_name, chef_name, items, total_amount, status, date_str].
    - Only orders with status 'Completed' represent realized revenue.
    - Date format contains YYYY-MM (e.g. '2026-09-15 19:30' -> Month: '2026-09').
    """
    orders = read_records(ORDERS_FILE)
    if not orders:
        print("\nNo order data available for reporting.")
        return

    monthly_sales = defaultdict(lambda: {"count": 0, "total": 0.0})
    chef_sales = defaultdict(lambda: {"count": 0, "total": 0.0})
    total_revenue = 0.0
    completed_count = 0
    pending_count = 0
    in_progress_count = 0

    for ord_row in orders:
        if len(ord_row) >= 8:
            chef_name = ord_row[3]
            try:
                amt = float(ord_row[5])
            except ValueError:
                amt = 0.0
            status = ord_row[6]
            date_str = ord_row[7]
            
            # Month extraction
            month_key = date_str[:7] if len(date_str) >= 7 else "Unknown"

            if status == STATUS_COMPLETED:
                completed_count += 1
                total_revenue += amt
                monthly_sales[month_key]["count"] += 1
                monthly_sales[month_key]["total"] += amt
                chef_sales[chef_name]["count"] += 1
                chef_sales[chef_name]["total"] += amt
            elif status == "In Progress":
                in_progress_count += 1
            else:
                pending_count += 1

    print("\n" + "=" * 70)
    print("                    RESTAURANT SALES REPORT")
    print("=" * 70)
    print(f"Total Completed Orders : {completed_count}")
    print(f"Total Realized Revenue : {CURRENCY_SYMBOL}{total_revenue:.2f}")
    print(f"Active Queue           : {in_progress_count} In Progress, {pending_count} Pending")
    print("-" * 70)

    # 1. Sales by Month
    print("\n--- SALES BREAKDOWN BY MONTH ---")
    print(f"{'MONTH (YYYY-MM)':<20} {'COMPLETED ORDERS':<20} {'TOTAL SALES':<20}")
    print("-" * 60)
    for month, data in sorted(monthly_sales.items()):
        print(f"{month:<20} {data['count']:<20} {CURRENCY_SYMBOL}{data['total']:<19.2f}")

    # 2. Sales by Chef
    print("\n--- SALES BREAKDOWN BY CHEF ---")
    print(f"{'CHEF NAME':<28} {'ORDERS FULFILLED':<20} {'TOTAL VALUE':<20}")
    print("-" * 70)
    for chef, data in sorted(chef_sales.items(), key=lambda x: x[1]['total'], reverse=True):
        print(f"{chef:<28} {data['count']:<20} {CURRENCY_SYMBOL}{data['total']:<19.2f}")
    print("=" * 70)


def view_customer_feedback() -> None:
    """
    Displays feedback records submitted by customers.

    Assumptions:
    - Feedback records are stored in feedback.txt.
    - Format: [feedback_id, customer_id, customer_name, rating, comments, date_str].
    """
    feedbacks = read_records(FEEDBACK_FILE)
    print("\n" + "=" * 80)
    print("                     CUSTOMER FEEDBACK LOG")
    print("=" * 80)
    if not feedbacks:
        print("No feedback submitted yet.")
    else:
        for fb in feedbacks:
            if len(fb) >= 6:
                fb_id, cust_id, cust_name, rating, comments, date_str = fb[0], fb[1], fb[2], fb[3], fb[4], fb[5]
                stars = "*" * int(rating) if rating.isdigit() else rating
                print(f"[{fb_id}] {date_str} - {cust_name} (Rating: {stars} / 5)")
                print(f"  Comment: \"{comments}\"")
                print("-" * 80)


def admin_dashboard(admin_user: dict) -> None:
    """
    Main menu loop for the Administrator role.

    Assumptions:
    - The admin_user dictionary contains authenticated user info.
    - Loop exits when user chooses the Logout option.
    """
    while True:
        print("\n" + "=" * 55)
        print(f"     ADMINISTRATOR PORTAL - {admin_user['full_name']}")
        print("=" * 55)
        print("1. Manage Staff (Manager & Chef)")
        print("2. View Sales Reports (By Month, By Chef)")
        print("3. View Customer Feedback")
        print("4. Update Own Profile")
        print("5. Logout")
        print("-" * 55)

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            while True:
                print("\n--- Staff Management Menu ---")
                print("1. List All Staff")
                print("2. Add Staff Member")
                print("3. Edit Staff Member")
                print("4. Delete Staff Member")
                print("5. Back to Admin Portal")
                sub_choice = input("Select option (1-5): ").strip()
                if sub_choice == "1":
                    list_staff_members()
                elif sub_choice == "2":
                    add_staff_member()
                elif sub_choice == "3":
                    edit_staff_member()
                elif sub_choice == "4":
                    delete_staff_member()
                elif sub_choice == "5":
                    break
                else:
                    print("Invalid choice, please select 1 to 5.")
        elif choice == "2":
            view_sales_reports()
        elif choice == "3":
            view_customer_feedback()
        elif choice == "4":
            admin_user = update_own_profile(admin_user)
        elif choice == "5":
            print("\nLogging out from Administrator portal. Goodbye!")
            break
        else:
            print("Invalid selection! Please enter a number from 1 to 5.")
