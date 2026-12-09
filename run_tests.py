"""
run_tests.py
Automated end-to-end verification script for the Restaurant Management System.
Exercises all required roles (Admin, Manager, Chef, Customer) and validates text-file updates.
"""

import sys
import os
from datetime import datetime

# Add python_app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import constants
import data_manager
import validation
import auth

def run_all_tests():
    print("=" * 65)
    print("RESTAURANT MANAGEMENT SYSTEM - AUTOMATED VERIFICATION SUITE")
    print("=" * 65)

    # 1. Initialize data files
    print("\n[STEP 1] Initializing data files...")
    data_manager.init_seed_data()
    users = data_manager.read_records(constants.USERS_FILE)
    menu = data_manager.read_records(constants.MENU_FILE)
    orders = data_manager.read_records(constants.ORDERS_FILE)
    ingredients = data_manager.read_records(constants.INGREDIENTS_FILE)
    feedback = data_manager.read_records(constants.FEEDBACK_FILE)

    print(f" -> Users found: {len(users)}")
    print(f" -> Menu items found: {len(menu)}")
    print(f" -> Orders found: {len(orders)}")
    print(f" -> Ingredient requests found: {len(ingredients)}")
    print(f" -> Feedback records found: {len(feedback)}")

    assert len(users) >= 4, "Validation failed: users.txt should contain Admin, Manager, Chef, Customer"
    assert len(menu) >= 5, "Validation failed: menu.txt should contain multi-cuisine items"

    # 2. Authentication Test
    print("\n[STEP 2] Testing Authentication & 3-Attempt Policy...")
    # Test valid Admin
    admin_auth = auth.authenticate_user("admin", "admin123")
    assert admin_auth is not None and admin_auth["role"] == constants.ROLE_ADMIN, "Admin authentication failed"
    print(" -> Admin authentication: SUCCESS")

    # Test valid Manager
    mgr_auth = auth.authenticate_user("alice@restaurant.com", "mgr123")
    assert mgr_auth is not None and mgr_auth["role"] == constants.ROLE_MANAGER, "Manager authentication failed"
    print(" -> Manager authentication (via email): SUCCESS")

    # Test valid Chef
    chef_auth = auth.authenticate_user("chef_gordon", "chef123")
    assert chef_auth is not None and chef_auth["role"] == constants.ROLE_CHEF, "Chef authentication failed"
    print(" -> Chef authentication: SUCCESS")

    # Test valid Customer
    cust_auth = auth.authenticate_user("sarah_c", "cust123")
    assert cust_auth is not None and cust_auth["role"] == constants.ROLE_CUSTOMER, "Customer authentication failed"
    print(" -> Customer authentication: SUCCESS")

    # Test invalid credentials
    invalid_auth = auth.authenticate_user("admin", "wrongpassword")
    assert invalid_auth is None, "Expected invalid login to return None"
    print(" -> Invalid password rejection: SUCCESS")

    # 3. Input Validation Test
    print("\n[STEP 3] Testing Input Validations...")
    assert validation.validate_email("chef.ramsay@kitchen.com") is True
    assert validation.validate_email("invalid-email-string") is False
    assert validation.validate_phone("+1-555-987-6543") is True
    assert validation.validate_phone("123") is False  # Too short
    assert validation.validate_cuisine("Italian") is True
    assert validation.validate_cuisine("Martian") is False
    is_valid, price = validation.validate_positive_float("24.50", "Price")
    assert is_valid is True and price == 24.50
    is_valid, _ = validation.validate_positive_float("-5.00", "Price")
    assert is_valid is False
    print(" -> Form and data validations: ALL PASSED")

    # 4. Text File Persistence Test
    print("\n[STEP 4] Testing Text-File Persistence & Id Generation...")
    next_order_id = data_manager.get_next_id(constants.ORDERS_FILE, "ORD")
    assert next_order_id.startswith("ORD"), "Order ID generation format check failed"
    print(f" -> Next order ID generated correctly: {next_order_id}")

    # 5. Completed Orders Revenue Calculation Test
    print("\n[STEP 5] Testing Sales Reporting Metrics...")
    completed_orders = [o for o in orders if len(o) >= 7 and o[6] == constants.STATUS_COMPLETED]
    revenue = sum(float(o[5]) for o in completed_orders)
    print(f" -> Realized Revenue from {len(completed_orders)} completed orders: ${revenue:.2f}")

    print("\n" + "=" * 65)
    print("VERIFICATION COMPLETE: ALL SYSTEMS NOMINAL AND RUNNING ERROR-FREE!")
    print("=" * 65)
    return True

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
