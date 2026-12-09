"""
data_manager.py
Handles all file I/O operations for reading and writing text-file records.
Maintains minimum text files: users.txt, menu.txt, orders.txt, ingredients.txt, and feedback.txt.
"""

import os
from datetime import datetime
from constants import (
    DATA_DIR,
    USERS_FILE,
    MENU_FILE,
    ORDERS_FILE,
    INGREDIENTS_FILE,
    FEEDBACK_FILE,
    RECORD_DELIMITER,
    ROLE_ADMIN,
    ROLE_MANAGER,
    ROLE_CHEF,
    ROLE_CUSTOMER,
    STATUS_PENDING,
    STATUS_IN_PROGRESS,
    STATUS_COMPLETED,
    ING_STATUS_REQUESTED,
    ING_STATUS_APPROVED,
    URGENCY_HIGH,
    URGENCY_MEDIUM,
    URGENCY_LOW,
    CUISINE_ITALIAN,
    CUISINE_JAPANESE,
    CUISINE_MEXICAN,
    CUISINE_INDIAN,
    CUISINE_AMERICAN
)

def ensure_data_directory() -> None:
    """
    Ensures that the directory intended for text file storage exists.

    Assumptions:
    - OS user has write permissions in the local python_app directory.
    - If directory exists, os.makedirs with exist_ok=True will silently succeed.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)


def read_records(file_path: str) -> list[list[str]]:
    """
    Reads lines from a pipe-delimited text file and returns a list of row field lists.

    Assumptions:
    - The file is encoded in UTF-8.
    - Lines starting with '#' or empty lines are ignored as comments or blank spacing.
    - Each data line contains values separated by RECORD_DELIMITER ('|').
    """
    ensure_data_directory()
    if not os.path.exists(file_path):
        return []
    
    records = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                fields = [field.strip() for field in stripped.split(RECORD_DELIMITER)]
                records.append(fields)
    except IOError as e:
        print(f"Error reading file {os.path.basename(file_path)}: {e}")
    return records


def write_records(file_path: str, records: list[list[str]]) -> bool:
    """
    Overwrites the specified text file with the provided matrix of string records.

    Assumptions:
    - Each record in 'records' is an iterable of strings.
    - Fields do not contain newline characters or raw RECORD_DELIMITER.
    - Atomic write prevents corruption by writing to a temporary file first if desired.
    """
    ensure_data_directory()
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            for rec in records:
                clean_fields = [str(col).strip().replace(RECORD_DELIMITER, "-") for col in rec]
                f.write(RECORD_DELIMITER.join(clean_fields) + "\n")
        return True
    except IOError as e:
        print(f"Error writing to file {os.path.basename(file_path)}: {e}")
        return False


def append_record(file_path: str, record: list[str]) -> bool:
    """
    Appends a single record line to the specified text file.

    Assumptions:
    - The file will be created if it does not already exist.
    - The record is appended at the end followed by a newline.
    """
    ensure_data_directory()
    try:
        with open(file_path, "a", encoding="utf-8") as f:
            clean_fields = [str(col).strip().replace(RECORD_DELIMITER, "-") for col in record]
            f.write(RECORD_DELIMITER.join(clean_fields) + "\n")
        return True
    except IOError as e:
        print(f"Error appending to file {os.path.basename(file_path)}: {e}")
        return False


def get_next_id(file_path: str, prefix: str) -> str:
    """
    Generates a consecutive unique ID for a file (e.g., U101, M201, ORD301).

    Assumptions:
    - Existing records have the ID in the first column (index 0).
    - IDs are formed as PREFIX followed by numeric digits.
    - If no records exist, default starts at prefix + '101'.
    """
    records = read_records(file_path)
    max_num = 100
    for r in records:
        if r and r[0].startswith(prefix):
            num_part = r[0][len(prefix):]
            if num_part.isdigit():
                max_num = max(max_num, int(num_part))
    return f"{prefix}{max_num + 1}"


def init_seed_data() -> None:
    """
    Seeds initial default data into the text files if they are empty or missing.

    Assumptions:
    - Called at application startup.
    - Default credentials provide at least one Admin, Manager, Chef, and Customer.
    - Default menu contains multiple cuisine types (Italian, Japanese, Mexican, Indian, American).
    """
    ensure_data_directory()

    # 1. Seed users.txt (Format: id|username|email|password|role|full_name|phone)
    if not os.path.exists(USERS_FILE) or os.path.getsize(USERS_FILE) == 0:
        seed_users = [
            ["U101", "admin", "admin@restaurant.com", "admin123", ROLE_ADMIN, "Arthur Pendelton (Admin)", "+1-555-0100"],
            ["U102", "manager_alice", "alice@restaurant.com", "mgr123", ROLE_MANAGER, "Alice Thornton (Manager)", "+1-555-0102"],
            ["U103", "chef_gordon", "gordon@restaurant.com", "chef123", ROLE_CHEF, "Chef Gordon Vance", "+1-555-0103"],
            ["U104", "chef_marco", "marco@restaurant.com", "chef123", ROLE_CHEF, "Chef Marco Bellini", "+1-555-0104"],
            ["U105", "sarah_c", "sarah.cole@example.com", "cust123", ROLE_CUSTOMER, "Sarah Cole", "+1-555-0105"],
            ["U106", "david_k", "david.kim@example.com", "cust123", ROLE_CUSTOMER, "David Kim", "+1-555-0106"]
        ]
        write_records(USERS_FILE, seed_users)

    # 2. Seed menu.txt (Format: item_id|name|cuisine|category|price|description|is_available)
    if not os.path.exists(MENU_FILE) or os.path.getsize(MENU_FILE) == 0:
        seed_menu = [
            ["M201", "Truffle Tagliolini", CUISINE_ITALIAN, "Main Course", "24.50", "Handmade egg pasta with black winter truffle and butter sauce", "Yes"],
            ["M202", "Margherita Verace", CUISINE_ITALIAN, "Main Course", "18.00", "San Marzano tomatoes, buffalo mozzarella, and fresh basil", "Yes"],
            ["M203", "Tiramisu Tradizionale", CUISINE_ITALIAN, "Dessert", "9.50", "Savoiardi soaked in espresso with whipped mascarpone cream", "Yes"],
            ["M204", "Wagyu Beef Ramen", CUISINE_JAPANESE, "Main Course", "22.00", "24-hour tonkotsu broth, seared A5 wagyu slice, ajitsuke tamago", "Yes"],
            ["M205", "Salmon Nigiri Set", CUISINE_JAPANESE, "Appetizer", "16.50", "Six pieces of Scottish salmon over seasoned koshihikari rice", "Yes"],
            ["M206", "Matcha Mille Crepe", CUISINE_JAPANESE, "Dessert", "10.00", "Twenty layered handmade crepes with Kyoto matcha pastry cream", "Yes"],
            ["M207", "Birria Tacos (3 pcs)", CUISINE_MEXICAN, "Main Course", "17.50", "Braised beef short rib in corn tortillas with rich dipping consomme", "Yes"],
            ["M208", "Fresh Guacamole & Chips", CUISINE_MEXICAN, "Appetizer", "11.00", "Hass avocado, pico de gallo, lime, and warm corn tortilla chips", "Yes"],
            ["M209", "Butter Chicken Delicacy", CUISINE_INDIAN, "Main Course", "20.50", "Tender chicken simmered in creamy spiced tomato butter sauce", "Yes"],
            ["M210", "Garlic Butter Naan", CUISINE_INDIAN, "Side", "4.50", "Clay oven baked flatbread brushed with roasted garlic butter", "Yes"],
            ["M211", "Classic Smash Burger", CUISINE_AMERICAN, "Main Course", "16.00", "Double dry-aged Angus beef patties, aged cheddar, secret sauce, fries", "Yes"],
            ["M212", "New York Cheesecake", CUISINE_AMERICAN, "Dessert", "8.50", "Vanilla bean cheesecake with wild berry compote", "Yes"]
        ]
        write_records(MENU_FILE, seed_menu)

    # 3. Seed orders.txt (Format: order_id|customer_id|customer_name|chef_name|item_details|total_amount|status|date_str)
    # item_details format: "ItemName:Qty:Price;ItemName2:Qty:Price"
    if not os.path.exists(ORDERS_FILE) or os.path.getsize(ORDERS_FILE) == 0:
        seed_orders = [
            ["ORD301", "U105", "Sarah Cole", "Chef Gordon Vance", "Truffle Tagliolini:1:24.50;Tiramisu Tradizionale:1:9.50", "34.00", STATUS_COMPLETED, "2026-09-15 19:30"],
            ["ORD302", "U106", "David Kim", "Chef Marco Bellini", "Wagyu Beef Ramen:2:22.00;Salmon Nigiri Set:1:16.50", "60.50", STATUS_COMPLETED, "2026-09-28 13:15"],
            ["ORD303", "U105", "Sarah Cole", "Chef Gordon Vance", "Birria Tacos (3 pcs):1:17.50;Fresh Guacamole & Chips:1:11.00", "28.50", STATUS_IN_PROGRESS, "2026-10-02 20:00"],
            ["ORD304", "U106", "David Kim", "Unassigned", "Butter Chicken Delicacy:1:20.50;Garlic Butter Naan:2:4.50", "29.50", STATUS_PENDING, "2026-10-05 18:45"]
        ]
        write_records(ORDERS_FILE, seed_orders)

    # 4. Seed ingredients.txt (Format: request_id|chef_id|chef_name|ingredient_name|quantity|unit|urgency|status|date_str)
    if not os.path.exists(INGREDIENTS_FILE) or os.path.getsize(INGREDIENTS_FILE) == 0:
        seed_ingredients = [
            ["ING401", "U103", "Chef Gordon Vance", "Black Winter Truffle", "500", "grams", URGENCY_HIGH, ING_STATUS_APPROVED, "2026-09-29"],
            ["ING402", "U103", "Chef Gordon Vance", "A5 Wagyu Beef Striploin", "12", "kg", URGENCY_HIGH, ING_STATUS_REQUESTED, "2026-10-03"],
            ["ING403", "U104", "Chef Marco Bellini", "San Marzano Canned Tomatoes", "25", "cans", URGENCY_MEDIUM, ING_STATUS_REQUESTED, "2026-10-04"],
            ["ING404", "U104", "Chef Marco Bellini", "Kyoto Uji Matcha Powder", "2", "kg", URGENCY_LOW, ING_STATUS_APPROVED, "2026-09-25"]
        ]
        write_records(INGREDIENTS_FILE, seed_ingredients)

    # 5. Seed feedback.txt (Format: feedback_id|customer_id|customer_name|rating|comments|date_str)
    if not os.path.exists(FEEDBACK_FILE) or os.path.getsize(FEEDBACK_FILE) == 0:
        seed_feedback = [
            ["FB501", "U105", "Sarah Cole", "5", "The handmade truffle tagliolini was heavenly! Outstanding service.", "2026-09-16"],
            ["FB502", "U106", "David Kim", "4", "The Wagyu broth was very rich and flavorful. Quick order turnaround.", "2026-09-29"],
            ["FB503", "U105", "Sarah Cole", "5", "Warm ambiance and authentic cuisine. The Tiramisu is a must-try.", "2026-10-03"]
        ]
        write_records(FEEDBACK_FILE, seed_feedback)
