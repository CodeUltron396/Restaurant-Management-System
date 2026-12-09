"""
constants.py
Defines symbolic constants for the Restaurant Management System.
Includes file paths, user roles, order statuses, cuisines, and application limits.
"""

import os

# --- BASE DIRECTORIES & FILE PATHS ---
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

USERS_FILE = os.path.join(DATA_DIR, "users.txt")
MENU_FILE = os.path.join(DATA_DIR, "menu.txt")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.txt")
INGREDIENTS_FILE = os.path.join(DATA_DIR, "ingredients.txt")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.txt")

# --- RECORD FORMAT & DELIMITER ---
# Assumption: Text files use a pipe '|' character as a delimiter.
# User inputs are scrubbed of this character to maintain data consistency.
RECORD_DELIMITER = "|"

# --- USER ROLES ---
ROLE_ADMIN = "Admin"
ROLE_MANAGER = "Manager"
ROLE_CHEF = "Chef"
ROLE_CUSTOMER = "Customer"

VALID_ROLES = [ROLE_ADMIN, ROLE_MANAGER, ROLE_CHEF, ROLE_CUSTOMER]
STAFF_ROLES = [ROLE_MANAGER, ROLE_CHEF]

# --- SECURITY & AUTHENTICATION LIMITS ---
MAX_LOGIN_ATTEMPTS = 3
MIN_PASSWORD_LENGTH = 4

# --- ORDER STATUSES ---
STATUS_PENDING = "Pending"
STATUS_IN_PROGRESS = "In Progress"
STATUS_COMPLETED = "Completed"

VALID_ORDER_STATUSES = [STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_COMPLETED]

# --- INGREDIENT REQUEST STATUSES & URGENCIES ---
ING_STATUS_REQUESTED = "Requested"
ING_STATUS_APPROVED = "Approved"
ING_STATUS_REJECTED = "Rejected"
ING_STATUS_FULFILLED = "Fulfilled"

VALID_ING_STATUSES = [
    ING_STATUS_REQUESTED,
    ING_STATUS_APPROVED,
    ING_STATUS_REJECTED,
    ING_STATUS_FULFILLED
]

URGENCY_LOW = "Low"
URGENCY_MEDIUM = "Medium"
URGENCY_HIGH = "High"
VALID_URGENCIES = [URGENCY_LOW, URGENCY_MEDIUM, URGENCY_HIGH]

# --- CUISINE TYPES ---
CUISINE_ITALIAN = "Italian"
CUISINE_JAPANESE = "Japanese"
CUISINE_MEXICAN = "Mexican"
CUISINE_INDIAN = "Indian"
CUISINE_AMERICAN = "American"
CUISINE_CHINESE = "Chinese"

VALID_CUISINES = [
    CUISINE_ITALIAN,
    CUISINE_JAPANESE,
    CUISINE_MEXICAN,
    CUISINE_INDIAN,
    CUISINE_AMERICAN,
    CUISINE_CHINESE
]

# --- GENERAL CONSTANTS ---
CURRENCY_SYMBOL = "$"
TAX_RATE = 0.08  # 8% sales tax
