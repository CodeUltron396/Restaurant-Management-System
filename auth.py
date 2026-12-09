"""
auth.py
Handles user authentication, login attempts tracking, and profile management.
Enforces the maximum of 3 login attempts policy and routes users by role.
"""

from constants import (
    USERS_FILE,
    MAX_LOGIN_ATTEMPTS,
    ROLE_CUSTOMER
)
from data_manager import read_records, write_records, get_next_id, append_record
from validation import (
    validate_non_empty,
    validate_email,
    validate_phone,
    validate_password,
    sanitize_input
)

def authenticate_user(credential: str, password: str) -> dict | None:
    """
    Checks user credentials against the users.txt records.
    Allows either username or email as the identifier.

    Assumptions:
    - User records follow format: [id, username, email, password, role, full_name, phone].
    - Username or email match is case-insensitive.
    - Password match is strictly case-sensitive.
    """
    users = read_records(USERS_FILE)
    clean_cred = credential.strip().lower()

    for u in users:
        if len(u) >= 7:
            user_id, username, email, pwd, role, full_name, phone = u[0], u[1], u[2], u[3], u[4], u[5], u[6]
            if (username.lower() == clean_cred or email.lower() == clean_cred) and pwd == password:
                return {
                    "id": user_id,
                    "username": username,
                    "email": email,
                    "password": pwd,
                    "role": role,
                    "full_name": full_name,
                    "phone": phone
                }
    return None


def login() -> dict | None:
    """
    Facilitates the user login flow prompting only for username/email and password.
    Enforces a strict maximum limit of three login attempts.

    Assumptions:
    - User inputs are read from standard input.
    - If 3 failed attempts occur, authentication fails and returns None.
    - Successful login returns user information dictionary.
    """
    print("\n" + "=" * 50)
    print("      RESTAURANT MANAGEMENT SYSTEM - LOGIN")
    print("=" * 50)
    print("Please key in your username or email and password.")

    attempts = 0
    while attempts < MAX_LOGIN_ATTEMPTS:
        attempts += 1
        print(f"\n[Attempt {attempts} of {MAX_LOGIN_ATTEMPTS}]")

        credential = input("Enter Username or Email: ").strip()
        if not credential:
            print("Error: Username/Email cannot be blank.")
            continue

        password = input("Enter Password: ").strip()
        if not password:
            print("Error: Password cannot be blank.")
            continue

        user = authenticate_user(credential, password)
        if user:
            print(f"\nLogin Successful! Welcome, {user['full_name']} ({user['role']})")
            return user
        else:
            remaining = MAX_LOGIN_ATTEMPTS - attempts
            if remaining > 0:
                print(f"Invalid credentials! You have {remaining} attempt(s) remaining.")
            else:
                print("\nMaximum login attempts exceeded! System access temporarily locked.")
                return None

    return None


def register_new_customer() -> bool:
    """
    Allows a new customer to register an account.

    Assumptions:
    - Role is automatically assigned as Customer.
    - Username and email must be unique in users.txt.
    """
    print("\n--- Register New Customer ---")
    username = sanitize_input(input("Enter Desired Username: "))
    if not validate_non_empty(username, "Username"):
        return False

    # Check username uniqueness
    users = read_records(USERS_FILE)
    for u in users:
        if len(u) >= 2 and u[1].lower() == username.lower():
            print("Error: Username already taken.")
            return False

    email = sanitize_input(input("Enter Email: "))
    if not validate_email(email):
        return False

    for u in users:
        if len(u) >= 3 and u[2].lower() == email.lower():
            print("Error: Email already registered.")
            return False

    password = input("Enter Password: ").strip()
    if not validate_password(password):
        return False

    full_name = sanitize_input(input("Enter Full Name: "))
    if not validate_non_empty(full_name, "Full Name"):
        return False

    phone = sanitize_input(input("Enter Phone Number: "))
    if not validate_phone(phone):
        return False

    user_id = get_next_id(USERS_FILE, "U")
    new_record = [user_id, username, email, password, ROLE_CUSTOMER, full_name, phone]
    if append_record(USERS_FILE, new_record):
        print(f"Registration successful! You may now login with your credentials (ID: {user_id}).")
        return True
    return False


def update_own_profile(user: dict) -> dict:
    """
    Allows any authenticated user (Admin, Manager, Chef, Customer) to update their personal profile.

    Assumptions:
    - User cannot alter their own assigned role or user ID.
    - Leaving a prompt blank keeps the existing value unchanged.
    - Changes are saved immediately to users.txt.
    """
    print("\n" + "=" * 50)
    print(f"         UPDATE PROFILE - {user['role'].upper()}")
    print("=" * 50)
    print(f"Current Full Name : {user['full_name']}")
    print(f"Current Email     : {user['email']}")
    print(f"Current Phone     : {user['phone']}")
    print("Press ENTER without typing to keep the current value.\n")

    new_name = sanitize_input(input(f"New Full Name [{user['full_name']}]: "))
    if not new_name:
        new_name = user['full_name']

    new_email = sanitize_input(input(f"New Email [{user['email']}]: "))
    if not new_email:
        new_email = user['email']
    else:
        if not validate_email(new_email):
            print("Profile update cancelled due to invalid email format.")
            return user

    new_phone = sanitize_input(input(f"New Phone [{user['phone']}]: "))
    if not new_phone:
        new_phone = user['phone']
    else:
        if not validate_phone(new_phone):
            print("Profile update cancelled due to invalid phone format.")
            return user

    new_pwd = input("New Password (leave blank to keep current): ").strip()
    if not new_pwd:
        new_pwd = user['password']
    else:
        if not validate_password(new_pwd):
            print("Profile update cancelled due to invalid password format.")
            return user

    # Apply update to text file
    users = read_records(USERS_FILE)
    updated = False
    for i, u in enumerate(users):
        if len(u) >= 7 and u[0] == user['id']:
            users[i] = [user['id'], user['username'], new_email, new_pwd, user['role'], new_name, new_phone]
            updated = True
            break

    if updated and write_records(USERS_FILE, users):
        user['full_name'] = new_name
        user['email'] = new_email
        user['phone'] = new_phone
        user['password'] = new_pwd
        print("\nProfile updated successfully!")
    else:
        print("\nFailed to update profile record.")

    return user
