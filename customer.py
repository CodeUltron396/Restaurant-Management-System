"""
customer.py
Module for Customer operations in the Restaurant Management System.
Functionalities:
1. View & order food by cuisine type (Add, Edit, Delete cart items) and pay to confirm
2. View order status in real time
3. Send feedback to the administrator
4. Update own profile
"""

from datetime import datetime
from constants import (
    MENU_FILE,
    ORDERS_FILE,
    FEEDBACK_FILE,
    VALID_CUISINES,
    STATUS_PENDING,
    CURRENCY_SYMBOL,
    TAX_RATE
)
from data_manager import read_records, write_records, append_record, get_next_id
from validation import (
    validate_non_empty,
    validate_positive_int,
    sanitize_input
)
from auth import update_own_profile


# ==========================================
# 1. VIEW MENU & ORDER FOOD BY CUISINE
# ==========================================

def display_menu_by_cuisine(selected_cuisine: str = None) -> list[list[str]]:
    """
    Displays available menu items optionally filtered by cuisine type.

    Assumptions:
    - Items are loaded from menu.txt.
    - Only items with 'is_available' == 'Yes' are available for ordering.
    """
    all_items = read_records(MENU_FILE)
    filtered = []

    print("\n" + "=" * 90)
    cuisine_title = f"{selected_cuisine.upper()} SPECIALTIES" if selected_cuisine else "ALL CUISINES"
    print(f"                      MENU CATALOG - {cuisine_title}")
    print("=" * 90)
    print(f"{'ID':<7} {'DISH NAME':<24} {'CUISINE':<12} {'CATEGORY':<14} {'PRICE':<10} {'DESCRIPTION'}")
    print("-" * 90)

    for item in all_items:
        if len(item) >= 7 and item[6].lower() == "yes":
            if not selected_cuisine or item[2].lower() == selected_cuisine.lower():
                filtered.append(item)
                print(f"{item[0]:<7} {item[1]:<24} {item[2]:<12} {item[3]:<14} {CURRENCY_SYMBOL}{float(item[4]):.2f}    {item[5][:30]}")

    if not filtered:
        print("No items currently available in this category.")
    print("-" * 90)
    return filtered


def manage_order_cart(customer_user: dict) -> None:
    """
    Manages customer ordering workflow: Add, Edit, Delete items from cart,
    and proceed to payment confirmation.

    Assumptions:
    - Cart is held in memory during the customer's session until checkout.
    - Cart items structure: { 'item_id': str, 'name': str, 'price': float, 'qty': int }.
    - On payment confirmation, order record is written to orders.txt.
    """
    cart: dict[str, dict] = {}  # key: item_id, val: {name, price, qty}

    while True:
        print("\n" + "=" * 60)
        print("                 ORDER FOOD & CART MANAGEMENT")
        print("=" * 60)
        print("1. Browse Menu by Cuisine & Add Dishes to Cart")
        print("2. View Current Cart")
        print("3. Edit Cart Item Quantity")
        print("4. Delete Dish from Cart")
        print("5. Pay to Confirm Order")
        print("6. Cancel & Back to Customer Menu")
        print("-" * 60)

        choice = input("Select an option (1-6): ").strip()

        if choice == "1":
            print("\nAvailable Cuisine Types:")
            print("0. All Cuisines")
            for idx, c in enumerate(VALID_CUISINES, 1):
                print(f"{idx}. {c}")
            
            c_choice = input(f"Select Cuisine (0-{len(VALID_CUISINES)}): ").strip()
            sel_cuisine = None
            if c_choice.isdigit():
                num = int(c_choice)
                if 1 <= num <= len(VALID_CUISINES):
                    sel_cuisine = VALID_CUISINES[num - 1]

            available_items = display_menu_by_cuisine(sel_cuisine)
            if not available_items:
                continue

            item_id = sanitize_input(input("\nEnter Menu Item ID to add to cart: ")).upper()
            selected = next((it for it in available_items if it[0] == item_id), None)
            if not selected:
                print("Error: Invalid Menu Item ID.")
                continue

            qty_str = input(f"Enter quantity for '{selected[1]}': ").strip()
            valid, qty = validate_positive_int(qty_str, "Quantity")
            if not valid:
                continue

            price = float(selected[4])
            if item_id in cart:
                cart[item_id]["qty"] += qty
            else:
                cart[item_id] = {
                    "name": selected[1],
                    "price": price,
                    "qty": qty
                }
            print(f"Added {qty}x '{selected[1]}' to your cart.")

        elif choice == "2":
            _display_cart(cart)

        elif choice == "3":
            if not cart:
                print("Your cart is empty.")
                continue
            _display_cart(cart)
            item_id = sanitize_input(input("\nEnter Item ID to modify quantity: ")).upper()
            if item_id not in cart:
                print("Item not found in cart.")
                continue
            new_qty_str = input(f"Enter new quantity for '{cart[item_id]['name']}': ").strip()
            valid, new_qty = validate_positive_int(new_qty_str, "Quantity")
            if valid:
                cart[item_id]["qty"] = new_qty
                print(f"Updated quantity to {new_qty}.")

        elif choice == "4":
            if not cart:
                print("Your cart is empty.")
                continue
            _display_cart(cart)
            item_id = sanitize_input(input("\nEnter Item ID to remove from cart: ")).upper()
            if item_id in cart:
                removed_name = cart.pop(item_id)["name"]
                print(f"Removed '{removed_name}' from cart.")
            else:
                print("Item not found in cart.")

        elif choice == "5":
            if not cart:
                print("Your cart is empty. Add items before checking out.")
                continue
            
            confirmed = _process_payment_and_confirm(customer_user, cart)
            if confirmed:
                cart.clear()
                break

        elif choice == "6":
            print("Returning to Customer Menu.")
            break
        else:
            print("Invalid choice, please enter 1 to 6.")


def _display_cart(cart: dict) -> float:
    """
    Displays active cart items, itemized subtotals, and total cost.

    Assumptions:
    - cart dictionary structure holds valid numeric prices and quantities.
    - Returns calculated subtotal float.
    """
    print("\n" + "-" * 65)
    print("                     YOUR ORDER CART")
    print("-" * 65)
    print(f"{'ID':<8} {'DISH NAME':<26} {'QTY':<6} {'PRICE':<10} {'SUBTOTAL':<10}")
    print("-" * 65)
    if not cart:
        print("Your cart is currently empty.")
        print("-" * 65)
        return 0.0

    subtotal = 0.0
    for item_id, info in cart.items():
        line_total = info["qty"] * info["price"]
        subtotal += line_total
        print(f"{item_id:<8} {info['name']:<26} {info['qty']:<6} {CURRENCY_SYMBOL}{info['price']:<9.2f} {CURRENCY_SYMBOL}{line_total:<9.2f}")
    
    tax = subtotal * TAX_RATE
    total = subtotal + tax
    print("-" * 65)
    print(f"{'Subtotal:':<52} {CURRENCY_SYMBOL}{subtotal:.2f}")
    print(f"{'Estimated Tax (8%):':<52} {CURRENCY_SYMBOL}{tax:.2f}")
    print(f"{'Grand Total:':<52} {CURRENCY_SYMBOL}{total:.2f}")
    print("-" * 65)
    return total


def _process_payment_and_confirm(customer_user: dict, cart: dict) -> bool:
    """
    Handles payment transaction verification and persists the confirmed order to orders.txt.

    Assumptions:
    - Payment simulation requires customer confirmation of simulated method (Credit/Debit or Cash).
    - Writes order record with status 'Pending' and assigned chef 'Unassigned'.
    """
    total = _display_cart(cart)
    print("\n--- PAYMENT METHOD SELECTION ---")
    print("1. Credit / Debit Card")
    print("2. Cash on Delivery / Counter")
    print("3. Mobile Payment (Apple Pay / Google Pay)")
    pay_choice = input("Select payment method (1-3): ").strip()
    if pay_choice not in ["1", "2", "3"]:
        print("Invalid payment method selected. Checkout aborted.")
        return False

    pay_confirm = input(f"Confirm payment of {CURRENCY_SYMBOL}{total:.2f}? Type 'PAY': ").strip().upper()
    if pay_confirm != "PAY":
        print("Payment cancelled.")
        return False

    # Serialize items: "Name:Qty:Price;Name2:Qty:Price"
    item_tokens = []
    for info in cart.values():
        item_tokens.append(f"{info['name']}:{info['qty']}:{info['price']:.2f}")
    items_serialized = ";".join(item_tokens)

    order_id = get_next_id(ORDERS_FILE, "ORD")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Format: order_id|customer_id|customer_name|chef_name|item_details|total_amount|status|date_str
    new_order = [
        order_id,
        customer_user["id"],
        customer_user["full_name"],
        "Unassigned",
        items_serialized,
        f"{total:.2f}",
        STATUS_PENDING,
        now_str
    ]

    if append_record(ORDERS_FILE, new_order):
        print("\n" + "=" * 60)
        print("           PAYMENT SUCCESSFUL - ORDER CONFIRMED!")
        print("=" * 60)
        print(f"Order ID       : {order_id}")
        print(f"Customer       : {customer_user['full_name']}")
        print(f"Total Paid     : {CURRENCY_SYMBOL}{total:.2f}")
        print(f"Initial Status : {STATUS_PENDING}")
        print("Your order has been transmitted to our kitchen chefs.")
        print("=" * 60)
        return True
    else:
        print("Failed to record order. Please try again.")
        return False


# ==========================================
# 2. VIEW ORDER STATUS
# ==========================================

def view_customer_order_status(customer_user: dict) -> None:
    """
    Displays the status of all orders placed by the current customer.

    Assumptions:
    - Orders are matched by customer_user['id'] or customer_user['full_name'].
    - Shows status progression: Pending -> In Progress -> Completed.
    """
    all_orders = read_records(ORDERS_FILE)
    my_orders = [o for o in all_orders if len(o) >= 8 and (o[1] == customer_user["id"] or o[2].lower() == customer_user["full_name"].lower())]

    print("\n" + "=" * 85)
    print(f"                   ORDER HISTORY & STATUS - {customer_user['full_name']}")
    print("=" * 85)
    print(f"{'ORDER ID':<10} {'DATE & TIME':<18} {'TOTAL':<10} {'CHEF':<20} {'STATUS':<15}")
    print("-" * 85)
    if not my_orders:
        print("You have not placed any orders yet.")
    else:
        for o in my_orders:
            o_id, _, _, chef_n, items_raw, total_val, status, date_str = o[:8]
            print(f"{o_id:<10} {date_str:<18} {CURRENCY_SYMBOL}{total_val:<9} {chef_n:<20} {status:<15}")
            
            # Print item details
            dishes = [it.split(":")[0] + " (x" + (it.split(":")[1] if len(it.split(":")) > 1 else "1") + ")" for it in items_raw.split(";") if it]
            print(f"   Items: {', '.join(dishes)}")
            print("-" * 85)


# ==========================================
# 3. SEND FEEDBACK TO ADMINISTRATOR
# ==========================================

def send_customer_feedback(customer_user: dict) -> bool:
    """
    Allows the customer to submit a rating and feedback comment to the Administrator.

    Assumptions:
    - Ratings must be an integer between 1 and 5.
    - Stored in feedback.txt: [feedback_id, customer_id, customer_name, rating, comments, date_str].
    """
    print("\n" + "=" * 55)
    print("            SEND FEEDBACK TO ADMINISTRATOR")
    print("=" * 55)

    rating_input = input("Enter your rating from 1 to 5 stars: ").strip()
    if not rating_input.isdigit() or not (1 <= int(rating_input) <= 5):
        print("Error: Rating must be an integer between 1 and 5.")
        return False

    comments = sanitize_input(input("Enter your comments or suggestions: "))
    if not validate_non_empty(comments, "Comments"):
        return False

    fb_id = get_next_id(FEEDBACK_FILE, "FB")
    today_str = datetime.now().strftime("%Y-%m-%d")

    record = [
        fb_id,
        customer_user["id"],
        customer_user["full_name"],
        rating_input,
        comments,
        today_str
    ]

    if append_record(FEEDBACK_FILE, record):
        print(f"\nThank you, {customer_user['full_name']}! Your feedback ({fb_id}) has been delivered to the Administrator.")
        return True
    return False


# ==========================================
# 4. CUSTOMER DASHBOARD LOOP
# ==========================================

def customer_dashboard(customer_user: dict) -> None:
    """
    Main menu loop for the Customer role.

    Assumptions:
    - Authenticated customer dictionary passed into function.
    - Loop exits on Logout option.
    """
    while True:
        print("\n" + "=" * 55)
        print(f"        CUSTOMER PORTAL - {customer_user['full_name']}")
        print("=" * 55)
        print("1. View Menu & Order Food (Add/Edit/Delete in Cart & Pay)")
        print("2. View Order Status")
        print("3. Send Feedback to Administrator")
        print("4. Update Own Profile")
        print("5. Logout")
        print("-" * 55)

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            manage_order_cart(customer_user)
        elif choice == "2":
            view_customer_order_status(customer_user)
        elif choice == "3":
            send_customer_feedback(customer_user)
        elif choice == "4":
            customer_user = update_own_profile(customer_user)
        elif choice == "5":
            print("\nLogging out from Customer portal. We hope to see you again soon!")
            break
        else:
            print("Invalid selection! Please enter a number from 1 to 5.")
