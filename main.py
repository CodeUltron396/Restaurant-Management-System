"""
main.py
Main entry point for the Restaurant Management System.
Orchestrates application initialization, role identification, and menu redirection.
Enforces the 3-attempt login rule and routes to Admin, Manager, Chef, or Customer portals.
"""

import sys
from constants import (
    ROLE_ADMIN,
    ROLE_MANAGER,
    ROLE_CHEF,
    ROLE_CUSTOMER
)
from data_manager import init_seed_data
from auth import login, register_new_customer
from admin import admin_dashboard
from manager import manager_dashboard
from chef import chef_dashboard
from customer import customer_dashboard


def print_system_banner() -> None:
    """
    Prints the welcome banner and system information.

    Assumptions:
    - Printed to standard output upon system startup.
    """
    print("\n" + "=" * 65)
    print("  * * * RESTAURANT MANAGEMENT & MULTI-CUISINE SYSTEM * * *")
    print("=" * 65)
    print("    Streamlined Operations for Admin, Manager, Chef & Customer")
    print("    Text-File Persistence Engine | Role-Based Access Control")
    print("=" * 65)


def route_user_by_role(user: dict) -> None:
    """
    Identifies the authenticated user's role and redirects to the appropriate portal.

    Assumptions:
    - User has successfully authenticated.
    - user['role'] is one of: 'Admin', 'Manager', 'Chef', or 'Customer'.
    """
    role = user.get("role")

    if role == ROLE_ADMIN:
        admin_dashboard(user)
    elif role == ROLE_MANAGER:
        manager_dashboard(user)
    elif role == ROLE_CHEF:
        chef_dashboard(user)
    elif role == ROLE_CUSTOMER:
        customer_dashboard(user)
    else:
        print(f"Error: Unrecognized user role '{role}'. Please contact system administrator.")


def main() -> None:
    """
    Main application loop. Initializes text-file data storage,
    presents entry choices (Login, Register, Exit), and routes active sessions.

    Assumptions:
    - Seed text files are generated if not present.
    - Application terminates cleanly when the user selects Exit.
    """
    # Initialize minimum required text files with seed records
    init_seed_data()
    print_system_banner()

    while True:
        print("\n" + "-" * 50)
        print("                 MAIN SELECTION MENU")
        print("-" * 50)
        print("1. Login (Admin / Manager / Chef / Customer)")
        print("2. Register as New Customer")
        print("3. Exit System")
        print("-" * 50)

        choice = input("Enter your choice (1-3): ").strip()

        if choice == "1":
            user = login()
            if user:
                route_user_by_role(user)
            else:
                print("\nAuthentication process ended. Returning to Main Menu.")
        elif choice == "2":
            register_new_customer()
        elif choice == "3":
            print("\nThank you for using the Restaurant Management System. Goodbye!\n")
            sys.exit(0)
        else:
            print("Invalid selection! Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
