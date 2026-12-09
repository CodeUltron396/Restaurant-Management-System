"""
manager.py
Module for Restaurant Manager operations.
Functionalities:
1. Manage Customer (Add, Edit, Delete, List)
2. Manage menu categories and pricing (Add, Edit, Delete, List)
3. View ingredients list requested by chef
4. Update own profile
"""

from constants import (
    USERS_FILE,
    MENU_FILE,
    INGREDIENTS_FILE,
    ROLE_CUSTOMER,
    VALID_CUISINES,
    CURRENCY_SYMBOL,
    ING_STATUS_APPROVED,
    ING_STATUS_REQUESTED
)
from data_manager import read_records, write_records, append_record, get_next_id
from validation import (
    validate_non_empty,
    validate_email,
    validate_phone,
    validate_password,
    validate_positive_float,
    validate_cuisine,
    sanitize_input
)
from auth import update_own_profile


# ==========================================
# 1. MANAGE CUSTOMER
# ==========================================

def list_customers() -> list[list[str]]:
    """
    Displays all registered customers stored in users.txt.

    Assumptions:
    - Customers are identified by role == 'Customer'.
    - Returns the list of customer records.
    """
    all_users = read_records(USERS_FILE)
    customers = [u for u in all_users if len(u) >= 7 and u[4] == ROLE_CUSTOMER]

    print("\n" + "=" * 80)
    print("                     REGISTERED CUSTOMERS LIST")
    print("=" * 80)
    print(f"{'ID':<8} {'USERNAME':<16} {'FULL NAME':<24} {'EMAIL':<22} {'PHONE':<15}")
    print("-" * 80)
    if not customers:
        print("No registered customers found.")
    else:
        for c in customers:
            print(f"{c[0]:<8} {c[1]:<16} {c[5]:<24} {c[2]:<22} {c[6]:<15}")
    print("-" * 80)
    return customers


def add_customer() -> bool:
    """
    Adds a new customer account directly from the manager portal.

    Assumptions:
    - Manager keys in username, email, initial password, full name, and phone.
    - Username and email must be unique across all existing users.
    """
    print("\n--- Add New Customer ---")
    username = sanitize_input(input("Enter Username: "))
    if not validate_non_empty(username, "Username"):
        return False

    all_users = read_records(USERS_FILE)
    for u in all_users:
        if len(u) >= 2 and u[1].lower() == username.lower():
            print("Error: Username already exists.")
            return False

    email = sanitize_input(input("Enter Email: "))
    if not validate_email(email):
        return False

    for u in all_users:
        if len(u) >= 3 and u[2].lower() == email.lower():
            print("Error: Email already exists.")
            return False

    password = input("Enter Password: ").strip()
    if not validate_password(password):
        return False

    full_name = sanitize_input(input("Enter Full Name: "))
    if not validate_non_empty(full_name, "Full Name"):
        return False

    phone = sanitize_input(input("Enter Phone: "))
    if not validate_phone(phone):
        return False

    new_id = get_next_id(USERS_FILE, "U")
    record = [new_id, username, email, password, ROLE_CUSTOMER, full_name, phone]

    if append_record(USERS_FILE, record):
        print(f"Success: Customer '{full_name}' created (ID: {new_id}).")
        return True
    return False


def edit_customer() -> bool:
    """
    Modifies an existing customer's contact or profile information.

    Assumptions:
    - Customer is identified by unique User ID.
    - Only users with role 'Customer' can be edited by the Manager here.
    """
    customers = list_customers()
    if not customers:
        return False

    target_id = sanitize_input(input("\nEnter Customer ID to edit: ")).upper()
    all_users = read_records(USERS_FILE)
    target_idx = -1

    for idx, u in enumerate(all_users):
        if len(u) >= 7 and u[0] == target_id:
            if u[4] != ROLE_CUSTOMER:
                print("Error: Targeted user is not a customer.")
                return False
            target_idx = idx
            break

    if target_idx == -1:
        print("Error: Customer ID not found.")
        return False

    current = all_users[target_idx]
    print(f"\nEditing Customer: {current[5]} (Username: {current[1]})")
    print("Press ENTER to keep the current value.\n")

    new_name = sanitize_input(input(f"Full Name [{current[5]}]: ")) or current[5]
    
    new_email = sanitize_input(input(f"Email [{current[2]}]: ")) or current[2]
    if new_email != current[2] and not validate_email(new_email):
        return False

    new_phone = sanitize_input(input(f"Phone [{current[6]}]: ")) or current[6]
    if new_phone != current[6] and not validate_phone(new_phone):
        return False

    new_pwd = input("Password (leave blank to keep current): ").strip() or current[3]
    if new_pwd != current[3] and not validate_password(new_pwd):
        return False

    all_users[target_idx] = [current[0], current[1], new_email, new_pwd, ROLE_CUSTOMER, new_name, new_phone]
    if write_records(USERS_FILE, all_users):
        print(f"Success: Customer {target_id} updated.")
        return True
    return False


def delete_customer() -> bool:
    """
    Deletes a customer account from users.txt.

    Assumptions:
    - Manager specifies Customer ID.
    - Only accounts with role 'Customer' can be removed here.
    """
    customers = list_customers()
    if not customers:
        return False

    target_id = sanitize_input(input("\nEnter Customer ID to delete: ")).upper()
    all_users = read_records(USERS_FILE)
    target = None

    for u in all_users:
        if len(u) >= 7 and u[0] == target_id:
            if u[4] != ROLE_CUSTOMER:
                print("Error: Targeted user is not a customer.")
                return False
            target = u
            break

    if not target:
        print("Error: Customer ID not found.")
        return False

    confirm = input(f"Confirm deletion of {target[5]}? Type 'YES': ").strip()
    if confirm != "YES":
        print("Deletion cancelled.")
        return False

    filtered = [u for u in all_users if u[0] != target_id]
    if write_records(USERS_FILE, filtered):
        print(f"Success: Customer {target_id} deleted.")
        return True
    return False


# ==========================================
# 2. MANAGE MENU CATEGORIES & PRICING
# ==========================================

def list_menu_items() -> list[list[str]]:
    """
    Displays all menu items categorized with cuisine type and pricing.

    Assumptions:
    - Menu records in menu.txt follow format:
      [item_id, name, cuisine, category, price, description, is_available].
    """
    menu_records = read_records(MENU_FILE)
    print("\n" + "=" * 90)
    print("                       RESTAURANT FOOD MENU CATALOG")
    print("=" * 90)
    print(f"{'ID':<7} {'NAME':<24} {'CUISINE':<12} {'CATEGORY':<14} {'PRICE':<10} {'AVAILABLE':<10}")
    print("-" * 90)
    if not menu_records:
        print("Menu is currently empty.")
    else:
        for m in menu_records:
            if len(m) >= 7:
                price_str = f"{CURRENCY_SYMBOL}{float(m[4]):.2f}" if m[4].replace('.', '', 1).isdigit() else m[4]
                print(f"{m[0]:<7} {m[1]:<24} {m[2]:<12} {m[3]:<14} {price_str:<10} {m[6]:<10}")
    print("-" * 90)
    return menu_records


def add_menu_item() -> bool:
    """
    Adds a new food dish with specific cuisine, category, and pricing.

    Assumptions:
    - Cuisine must be one of the supported types (Italian, Japanese, Mexican, Indian, American, Chinese).
    - Price must be a strictly positive float.
    """
    print("\n--- Add New Menu Item ---")
    name = sanitize_input(input("Enter Dish Name: "))
    if not validate_non_empty(name, "Dish Name"):
        return False

    print(f"Supported Cuisines: {', '.join(VALID_CUISINES)}")
    cuisine = sanitize_input(input("Enter Cuisine: ")).title()
    if not validate_cuisine(cuisine):
        return False

    category = sanitize_input(input("Enter Category (e.g. Appetizer, Main Course, Dessert, Side): "))
    if not validate_non_empty(category, "Category"):
        return False

    price_input = input("Enter Price in USD (e.g. 19.50): ")
    valid, price = validate_positive_float(price_input, "Price")
    if not valid:
        return False

    description = sanitize_input(input("Enter Brief Description: "))
    if not validate_non_empty(description, "Description"):
        description = "Freshly prepared house specialty."

    available = sanitize_input(input("Available for ordering? (Yes/No) [Yes]: ")).title() or "Yes"
    if available not in ["Yes", "No"]:
        available = "Yes"

    new_id = get_next_id(MENU_FILE, "M")
    new_item = [new_id, name, cuisine, category, f"{price:.2f}", description, available]

    if append_record(MENU_FILE, new_item):
        print(f"\nSuccess: Added '{name}' ({cuisine}) priced at {CURRENCY_SYMBOL}{price:.2f} (ID: {new_id}).")
        return True
    return False


def edit_menu_item() -> bool:
    """
    Edits the category, pricing, description, or availability of an existing menu item.

    Assumptions:
    - Item ID must match an existing record in menu.txt.
    - Leaving a prompt empty retains the existing value.
    """
    menu_records = list_menu_items()
    if not menu_records:
        return False

    target_id = sanitize_input(input("\nEnter Menu Item ID to edit: ")).upper()
    target_idx = -1

    for idx, item in enumerate(menu_records):
        if len(item) >= 7 and item[0] == target_id:
            target_idx = idx
            break

    if target_idx == -1:
        print("Error: Menu item ID not found.")
        return False

    cur = menu_records[target_idx]
    print(f"\nEditing: {cur[1]} ({cur[2]} / {cur[3]}) - Current Price: {CURRENCY_SYMBOL}{cur[4]}")
    print("Press ENTER to keep the current value.\n")

    new_name = sanitize_input(input(f"Dish Name [{cur[1]}]: ")) or cur[1]
    
    new_cuisine = sanitize_input(input(f"Cuisine ({', '.join(VALID_CUISINES)}) [{cur[2]}]: ")).title() or cur[2]
    if new_cuisine != cur[2] and not validate_cuisine(new_cuisine):
        return False

    new_category = sanitize_input(input(f"Category [{cur[3]}]: ")) or cur[3]

    price_input = input(f"Price [{cur[4]}]: ").strip()
    if price_input:
        valid, price_val = validate_positive_float(price_input, "Price")
        if not valid:
            return False
        new_price_str = f"{price_val:.2f}"
    else:
        new_price_str = cur[4]

    new_desc = sanitize_input(input(f"Description [{cur[5]}]: ")) or cur[5]
    new_avail = sanitize_input(input(f"Available (Yes/No) [{cur[6]}]: ")).title() or cur[6]
    if new_avail not in ["Yes", "No"]:
        new_avail = cur[6]

    menu_records[target_idx] = [cur[0], new_name, new_cuisine, new_category, new_price_str, new_desc, new_avail]
    if write_records(MENU_FILE, menu_records):
        print(f"\nSuccess: Menu item {target_id} updated.")
        return True
    return False


def delete_menu_item() -> bool:
    """
    Removes a dish from the menu catalog.

    Assumptions:
    - Item ID must exist in menu.txt.
    - Requires explicit confirmation.
    """
    menu_records = list_menu_items()
    if not menu_records:
        return False

    target_id = sanitize_input(input("\nEnter Menu Item ID to delete: ")).upper()
    existing = next((m for m in menu_records if len(m) >= 7 and m[0] == target_id), None)

    if not existing:
        print("Error: Menu item ID not found.")
        return False

    confirm = input(f"Confirm deletion of '{existing[1]}'? Type 'YES': ").strip()
    if confirm != "YES":
        print("Deletion cancelled.")
        return False

    filtered = [m for m in menu_records if m[0] != target_id]
    if write_records(MENU_FILE, filtered):
        print(f"Success: Menu item {target_id} removed from catalog.")
        return True
    return False


# ==========================================
# 3. VIEW INGREDIENTS REQUESTED BY CHEF
# ==========================================

def view_chef_ingredient_requests() -> None:
    """
    Displays the complete list of ingredient requests submitted by chefs.
    Provides option for the Manager to approve or update request status.

    Assumptions:
    - Ingredients requests are loaded from ingredients.txt.
    - Format: [request_id, chef_id, chef_name, ingredient_name, quantity, unit, urgency, status, date_str].
    """
    requests = read_records(INGREDIENTS_FILE)
    print("\n" + "=" * 90)
    print("                    CHEF INGREDIENT REQUISITION LIST")
    print("=" * 90)
    print(f"{'REQ ID':<8} {'DATE':<12} {'CHEF':<20} {'INGREDIENT':<22} {'QTY & UNIT':<14} {'STATUS':<10}")
    print("-" * 90)
    if not requests:
        print("No ingredient requests recorded.")
        return

    for r in requests:
        if len(r) >= 9:
            qty_unit = f"{r[4]} {r[5]}"
            print(f"{r[0]:<8} {r[8]:<12} {r[2]:<20} {r[3]:<22} {qty_unit:<14} {r[7]:<10}")
    print("-" * 90)

    # Allow manager to approve a pending request
    action = input("\nWould you like to approve a request? (y/n): ").strip().lower()
    if action == "y":
        req_id = sanitize_input(input("Enter Request ID to approve: ")).upper()
        found = False
        for idx, r in enumerate(requests):
            if len(r) >= 9 and r[0] == req_id:
                requests[idx][7] = ING_STATUS_APPROVED
                found = True
                break
        if found:
            write_records(INGREDIENTS_FILE, requests)
            print(f"Success: Request {req_id} marked as '{ING_STATUS_APPROVED}'.")
        else:
            print("Request ID not found.")


# ==========================================
# 4. MANAGER DASHBOARD LOOP
# ==========================================

def manager_dashboard(manager_user: dict) -> None:
    """
    Main portal menu loop for the Manager role.

    Assumptions:
    - Authenticated manager dictionary passed into the function.
    - Loop exits on Logout option.
    """
    while True:
        print("\n" + "=" * 55)
        print(f"       MANAGER PORTAL - {manager_user['full_name']}")
        print("=" * 55)
        print("1. Manage Customers (Add, Edit, Delete, List)")
        print("2. Manage Menu Categories & Pricing (Add, Edit, Delete, List)")
        print("3. View Ingredients List Requested by Chef")
        print("4. Update Own Profile")
        print("5. Logout")
        print("-" * 55)

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            while True:
                print("\n--- Customer Management ---")
                print("1. List All Customers")
                print("2. Add Customer")
                print("3. Edit Customer")
                print("4. Delete Customer")
                print("5. Back to Manager Menu")
                c_choice = input("Select (1-5): ").strip()
                if c_choice == "1":
                    list_customers()
                elif c_choice == "2":
                    add_customer()
                elif c_choice == "3":
                    edit_customer()
                elif c_choice == "4":
                    delete_customer()
                elif c_choice == "5":
                    break
                else:
                    print("Invalid choice.")
        elif choice == "2":
            while True:
                print("\n--- Menu & Pricing Management ---")
                print("1. List Food Menu")
                print("2. Add Menu Item")
                print("3. Edit Menu Item / Price")
                print("4. Delete Menu Item")
                print("5. Back to Manager Menu")
                m_choice = input("Select (1-5): ").strip()
                if m_choice == "1":
                    list_menu_items()
                elif m_choice == "2":
                    add_menu_item()
                elif m_choice == "3":
                    edit_menu_item()
                elif m_choice == "4":
                    delete_menu_item()
                elif m_choice == "5":
                    break
                else:
                    print("Invalid choice.")
        elif choice == "3":
            view_chef_ingredient_requests()
        elif choice == "4":
            manager_user = update_own_profile(manager_user)
        elif choice == "5":
            print("\nLogging out from Manager portal. Goodbye!")
            break
        else:
            print("Invalid selection! Please enter a number from 1 to 5.")
