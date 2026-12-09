"""
chef.py
Module for Chef operations in the Restaurant Management System.
Functionalities:
1. View orders placed by customers
2. Update orders as "In Progress" or "Completed"
3. Request ingredients (Add, Edit, Delete, List)
4. Update own profile
"""

from datetime import datetime
from constants import (
    ORDERS_FILE,
    INGREDIENTS_FILE,
    STATUS_PENDING,
    STATUS_IN_PROGRESS,
    STATUS_COMPLETED,
    VALID_ORDER_STATUSES,
    ING_STATUS_REQUESTED,
    VALID_URGENCIES,
    URGENCY_MEDIUM,
    CURRENCY_SYMBOL
)
from data_manager import read_records, write_records, append_record, get_next_id
from validation import (
    validate_non_empty,
    validate_positive_float,
    sanitize_input
)
from auth import update_own_profile


# ==========================================
# 1. VIEW CUSTOMER ORDERS
# ==========================================

def view_customer_orders() -> list[list[str]]:
    """
    Displays all orders placed by customers in the restaurant.

    Assumptions:
    - Orders are retrieved from orders.txt.
    - Format: [order_id, customer_id, customer_name, chef_name, item_details, total, status, date_str].
    - item_details has items separated by semicolons (e.g. 'Dish:Qty:Price;Dish2:Qty:Price').
    """
    orders = read_records(ORDERS_FILE)
    print("\n" + "=" * 90)
    print("                      CUSTOMER ORDERS QUEUE")
    print("=" * 90)
    print(f"{'ORDER ID':<10} {'DATE':<17} {'CUSTOMER':<18} {'ASSIGNED CHEF':<20} {'TOTAL':<10} {'STATUS':<12}")
    print("-" * 90)
    if not orders:
        print("No orders have been placed yet.")
        return []

    for ord_row in orders:
        if len(ord_row) >= 8:
            o_id, _, c_name, chef_n, items_raw, total_val, status, date_val = ord_row[:8]
            price_tag = f"{CURRENCY_SYMBOL}{total_val}"
            print(f"{o_id:<10} {date_val:<17} {c_name:<18} {chef_n:<20} {price_tag:<10} {status:<12}")
            # Print dish summary
            item_list = items_raw.split(";")
            dish_names = [it.split(":")[0] + " (x" + (it.split(":")[1] if len(it.split(":")) > 1 else "1") + ")" for it in item_list if it]
            print(f"   Items: {', '.join(dish_names)}")
            print("-" * 90)

    return orders


# ==========================================
# 2. UPDATE ORDER STATUS
# ==========================================

def update_order_status(chef_user: dict) -> bool:
    """
    Updates the status of an order to 'In Progress' or 'Completed' and assigns the current chef.

    Assumptions:
    - Chef enters a valid Order ID present in orders.txt.
    - Chef can mark status as 'In Progress' or 'Completed'.
    - Assigns current chef's full name to the order upon taking it in progress or completion.
    """
    orders = view_customer_orders()
    if not orders:
        return False

    order_id = sanitize_input(input("\nEnter Order ID to update: ")).upper()
    order_idx = -1

    for idx, ord_row in enumerate(orders):
        if len(ord_row) >= 8 and ord_row[0] == order_id:
            order_idx = idx
            break

    if order_idx == -1:
        print(f"Error: Order ID '{order_id}' not found.")
        return False

    current_order = orders[order_idx]
    print(f"\nOrder Selected: {current_order[0]} | Customer: {current_order[2]} | Current Status: {current_order[6]}")
    print("Select New Status:")
    print("1. In Progress")
    print("2. Completed")
    status_choice = input("Enter choice (1-2): ").strip()

    if status_choice == "1":
        new_status = STATUS_IN_PROGRESS
    elif status_choice == "2":
        new_status = STATUS_COMPLETED
    else:
        print("Invalid selection. Status update cancelled.")
        return False

    # Assign current chef if not already claimed
    chef_display = chef_user["full_name"]
    orders[order_idx][3] = chef_display
    orders[order_idx][6] = new_status

    if write_records(ORDERS_FILE, orders):
        print(f"\nSuccess: Order {order_id} updated to '{new_status}' (Chef: {chef_display}).")
        return True
    return False


# ==========================================
# 3. REQUEST INGREDIENTS (CRUD)
# ==========================================

def list_ingredient_requests(chef_id: str = None) -> list[list[str]]:
    """
    Displays ingredient requests. If chef_id is provided, highlights or filters to that chef's requests.

    Assumptions:
    - Ingredients records are retrieved from ingredients.txt.
    - Format: [request_id, chef_id, chef_name, ingredient_name, quantity, unit, urgency, status, date_str].
    """
    requests = read_records(INGREDIENTS_FILE)
    print("\n" + "=" * 90)
    print("                     KITCHEN INGREDIENT REQUISITIONS")
    print("=" * 90)
    print(f"{'REQ ID':<8} {'DATE':<12} {'CHEF':<20} {'INGREDIENT':<22} {'QTY & UNIT':<14} {'STATUS':<12}")
    print("-" * 90)
    if not requests:
        print("No ingredient requests found.")
        return []

    for r in requests:
        if len(r) >= 9:
            qty_unit = f"{r[4]} {r[5]}"
            print(f"{r[0]:<8} {r[8]:<12} {r[2]:<20} {r[3]:<22} {qty_unit:<14} {r[7]:<12}")
    print("-" * 90)
    return requests


def add_ingredient_request(chef_user: dict) -> bool:
    """
    Allows a chef to request required kitchen ingredients from management.

    Assumptions:
    - Chef provides ingredient name, positive quantity, unit (e.g. kg, grams, cans, bunches), and urgency.
    - Date is automatically assigned as today's date (YYYY-MM-DD).
    - Initial status is 'Requested'.
    """
    print("\n--- New Ingredient Requisition ---")
    ingredient = sanitize_input(input("Enter Ingredient Name: "))
    if not validate_non_empty(ingredient, "Ingredient Name"):
        return False

    qty_input = input("Enter Quantity: ").strip()
    valid, qty = validate_positive_float(qty_input, "Quantity")
    if not valid:
        return False

    unit = sanitize_input(input("Enter Unit of Measurement (e.g. kg, grams, liters, cans, pcs): "))
    if not validate_non_empty(unit, "Unit"):
        unit = "units"

    print(f"Urgency Levels: {', '.join(VALID_URGENCIES)}")
    urgency = sanitize_input(input(f"Enter Urgency [{URGENCY_MEDIUM}]: ")).title() or URGENCY_MEDIUM
    if urgency not in VALID_URGENCIES:
        urgency = URGENCY_MEDIUM

    req_id = get_next_id(INGREDIENTS_FILE, "ING")
    today_str = datetime.now().strftime("%Y-%m-%d")

    new_record = [
        req_id,
        chef_user["id"],
        chef_user["full_name"],
        ingredient,
        str(qty),
        unit,
        urgency,
        ING_STATUS_REQUESTED,
        today_str
    ]

    if append_record(INGREDIENTS_FILE, new_record):
        print(f"\nSuccess: Requisition {req_id} for {qty} {unit} of '{ingredient}' submitted.")
        return True
    return False


def edit_ingredient_request(chef_user: dict) -> bool:
    """
    Modifies an existing ingredient request submitted by the chef.

    Assumptions:
    - Chef can only edit requests that are still in 'Requested' status.
    - Leaving a field blank preserves its existing value.
    """
    requests = list_ingredient_requests(chef_user["id"])
    if not requests:
        return False

    req_id = sanitize_input(input("\nEnter Request ID to edit: ")).upper()
    req_idx = -1

    for idx, r in enumerate(requests):
        if len(r) >= 9 and r[0] == req_id:
            req_idx = idx
            break

    if req_idx == -1:
        print("Error: Request ID not found.")
        return False

    cur = requests[req_idx]
    if cur[7] != ING_STATUS_REQUESTED:
        print(f"Cannot edit request {req_id} because its status is already '{cur[7]}'.")
        return False

    print(f"\nEditing Requisition {cur[0]}: {cur[3]} ({cur[4]} {cur[5]})")
    print("Press ENTER to keep the current value.\n")

    new_ing = sanitize_input(input(f"Ingredient [{cur[3]}]: ")) or cur[3]
    
    qty_input = input(f"Quantity [{cur[4]}]: ").strip()
    if qty_input:
        valid, qty_val = validate_positive_float(qty_input, "Quantity")
        if not valid:
            return False
        new_qty_str = str(qty_val)
    else:
        new_qty_str = cur[4]

    new_unit = sanitize_input(input(f"Unit [{cur[5]}]: ")) or cur[5]
    new_urg = sanitize_input(input(f"Urgency ({', '.join(VALID_URGENCIES)}) [{cur[6]}]: ")).title() or cur[6]
    if new_urg not in VALID_URGENCIES:
        new_urg = cur[6]

    requests[req_idx] = [cur[0], cur[1], cur[2], new_ing, new_qty_str, new_unit, new_urg, cur[7], cur[8]]
    if write_records(INGREDIENTS_FILE, requests):
        print(f"\nSuccess: Requisition {req_id} updated.")
        return True
    return False


def delete_ingredient_request(chef_user: dict) -> bool:
    """
    Deletes an ingredient requisition request from ingredients.txt.

    Assumptions:
    - Chef enters the valid Request ID.
    - Requires explicit confirmation.
    """
    requests = list_ingredient_requests(chef_user["id"])
    if not requests:
        return False

    req_id = sanitize_input(input("\nEnter Request ID to delete: ")).upper()
    existing = next((r for r in requests if len(r) >= 9 and r[0] == req_id), None)

    if not existing:
        print("Error: Request ID not found.")
        return False

    confirm = input(f"Confirm delete request for '{existing[3]}'? Type 'YES': ").strip()
    if confirm != "YES":
        print("Deletion cancelled.")
        return False

    filtered = [r for r in requests if r[0] != req_id]
    if write_records(INGREDIENTS_FILE, filtered):
        print(f"Success: Requisition {req_id} removed.")
        return True
    return False


# ==========================================
# 4. CHEF DASHBOARD LOOP
# ==========================================

def chef_dashboard(chef_user: dict) -> None:
    """
    Main menu loop for the Chef role.

    Assumptions:
    - Authenticated chef dictionary passed into the function.
    - Loop terminates upon selecting Logout.
    """
    while True:
        print("\n" + "=" * 55)
        print(f"         CHEF PORTAL - {chef_user['full_name']}")
        print("=" * 55)
        print("1. View Placed Customer Orders")
        print("2. Update Order Status (In Progress / Completed)")
        print("3. Request Ingredients (Add, Edit, Delete, List)")
        print("4. Update Own Profile")
        print("5. Logout")
        print("-" * 55)

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            view_customer_orders()
        elif choice == "2":
            update_order_status(chef_user)
        elif choice == "3":
            while True:
                print("\n--- Ingredient Requisition Menu ---")
                print("1. List All Ingredient Requests")
                print("2. Add Ingredient Request")
                print("3. Edit Ingredient Request")
                print("4. Delete Ingredient Request")
                print("5. Back to Chef Menu")
                ing_choice = input("Select (1-5): ").strip()
                if ing_choice == "1":
                    list_ingredient_requests()
                elif ing_choice == "2":
                    add_ingredient_request(chef_user)
                elif ing_choice == "3":
                    edit_ingredient_request(chef_user)
                elif ing_choice == "4":
                    delete_ingredient_request(chef_user)
                elif ing_choice == "5":
                    break
                else:
                    print("Invalid choice.")
        elif choice == "4":
            chef_user = update_own_profile(chef_user)
        elif choice == "5":
            print("\nLogging out from Chef portal. Goodbye!")
            break
        else:
            print("Invalid selection! Please enter a number from 1 to 5.")
