# Task 1 - Validators
# These are simple helper functions that check if input data is valid.
# They return True (valid) or False (invalid) — no side effects.

import uuid


def validate_amount(amount) -> bool:
    """Amount must be a whole number (int) greater than zero. No decimals, no strings."""
    if not isinstance(amount, int) or isinstance(amount, bool):
        return False
    return amount >= 1


def validate_currency(currency) -> bool:
    """Currency must be exactly 3 characters, e.g. 'usd', 'eur'."""
    if not isinstance(currency, str):
        return False
    return len(currency) == 3


def validate_email(email) -> bool:
    """Email must contain both '@' and '.' characters."""
    if not isinstance(email, str) or not email:
        return False
    return "@" in email and "." in email


def generate_id(prefix: str) -> str:
    """Generate a short unique ID like 'pay_3f8a1b2c' for payments, 'cus_...' for customers."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"
