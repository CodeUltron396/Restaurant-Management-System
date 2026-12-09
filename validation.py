"""
validation.py
Provides comprehensive validation utilities for user inputs across the Restaurant Management System.
Ensures data consistency, formatting correctness, and prevents delimiter injection.
"""

import re
from constants import (
    RECORD_DELIMITER,
    VALID_ROLES,
    STAFF_ROLES,
    VALID_CUISINES,
    MIN_PASSWORD_LENGTH
)

def validate_non_empty(value: str, field_name: str = "Field") -> bool:
    """
    Validates that a string value is not empty or composed solely of whitespace.

    Assumptions:
    - Input 'value' is a string or can be converted to one.
    - Whitespace-only strings are considered invalid.
    """
    if not value or not str(value).strip():
        print(f"Error: {field_name} cannot be empty.")
        return False
    return True


def sanitize_input(value: str) -> str:
    """
    Sanitizes string input by trimming whitespace and replacing delimiter characters.

    Assumptions:
    - Text files use RECORD_DELIMITER ('|') and line breaks ('\\n', '\\r');
      replacing them with spaces ensures file parsing integrity.
    """
    if value is None:
        return ""
    cleaned = str(value).strip()
    cleaned = cleaned.replace(RECORD_DELIMITER, "-")
    cleaned = cleaned.replace("\n", " ").replace("\r", " ")
    return cleaned


def validate_email(email: str) -> bool:
    """
    Validates an email address format using standard regular expression pattern.

    Assumptions:
    - Email must follow format 'user@domain.tld' with valid alphanumeric characters and standard symbols.
    - Input is non-empty.
    """
    if not validate_non_empty(email, "Email"):
        return False
    
    cleaned = email.strip()
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    if not re.match(pattern, cleaned):
        print("Error: Invalid email format. Example: user@example.com")
        return False
    return True


def validate_phone(phone: str) -> bool:
    """
    Validates that a phone number contains between 7 and 15 digits/symbols.

    Assumptions:
    - Phone numbers can optionally start with '+' and contain digits, dashes, and spaces.
    - Phone number must contain at least 7 digits.
    """
    if not validate_non_empty(phone, "Phone number"):
        return False
    
    cleaned = phone.strip()
    digits = re.sub(r"[^\d]", "", cleaned)
    if len(digits) < 7 or len(digits) > 15:
        print("Error: Phone number must contain between 7 and 15 numeric digits.")
        return False
    return True


def validate_positive_float(value_str: str, field_name: str = "Price") -> tuple[bool, float]:
    """
    Validates that an input string represents a strictly positive floating point number.

    Assumptions:
    - Input represents a currency or numeric quantity.
    - Value must be strictly greater than 0.00.
    """
    try:
        val = float(value_str.strip())
        if val <= 0:
            print(f"Error: {field_name} must be greater than zero.")
            return False, 0.0
        return True, round(val, 2)
    except (ValueError, AttributeError):
        print(f"Error: {field_name} must be a valid numeric value.")
        return False, 0.0


def validate_positive_int(value_str: str, field_name: str = "Quantity") -> tuple[bool, int]:
    """
    Validates that an input string represents a positive whole integer.

    Assumptions:
    - Quantities cannot be fractional or negative.
    - Value must be an integer >= 1.
    """
    try:
        val = int(value_str.strip())
        if val < 1:
            print(f"Error: {field_name} must be at least 1.")
            return False, 0
        return True, val
    except (ValueError, AttributeError):
        print(f"Error: {field_name} must be a valid whole integer.")
        return False, 0


def validate_role(role: str, staff_only: bool = False) -> bool:
    """
    Validates whether the specified role is permissible in the system.

    Assumptions:
    - Role comparisons are case-insensitive and normalized to Title Case.
    - If staff_only is True, only 'Manager' or 'Chef' are allowed.
    """
    allowed = STAFF_ROLES if staff_only else VALID_ROLES
    normalized = role.strip().title()
    if normalized not in allowed:
        print(f"Error: Invalid role '{role}'. Allowed roles: {', '.join(allowed)}")
        return False
    return True


def validate_cuisine(cuisine: str) -> bool:
    """
    Validates whether the specified cuisine is supported.

    Assumptions:
    - Cuisine comparison is case-insensitive and normalized.
    - Allowed cuisines are defined in constants.VALID_CUISINES.
    """
    normalized = cuisine.strip().title()
    if normalized not in VALID_CUISINES:
        print(f"Error: Invalid cuisine. Available: {', '.join(VALID_CUISINES)}")
        return False
    return True


def validate_password(password: str) -> bool:
    """
    Validates password length and structure.

    Assumptions:
    - Passwords must meet or exceed MIN_PASSWORD_LENGTH characters.
    - Password cannot be purely blank spaces.
    """
    if not password or len(password.strip()) < MIN_PASSWORD_LENGTH:
        print(f"Error: Password must be at least {MIN_PASSWORD_LENGTH} characters long.")
        return False
    return True
