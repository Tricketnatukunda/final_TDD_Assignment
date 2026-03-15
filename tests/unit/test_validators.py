# Task 1 — Unit Tests for Validators
#
# These tests check our small helper functions in app/utils/validators.py.
# They are pure unit tests: no database, no HTTP, just function calls.
#
# TDD Rule: Write the test first (RED), then make it pass (GREEN), then tidy (REFACTOR).

import pytest
from app.utils.validators import (
    validate_amount,
    validate_currency,
    validate_email,
    generate_id,
)


# ── validate_amount ────────────────────────────────────────────────────────────

def test_validate_amount_returns_true_for_100():
    assert validate_amount(100) is True


def test_validate_amount_returns_true_for_minimum_value_of_1():
    # 1 is the smallest valid amount
    assert validate_amount(1) is True


def test_validate_amount_returns_false_for_zero():
    assert validate_amount(0) is False


def test_validate_amount_returns_false_for_negative_number():
    assert validate_amount(-1) is False


def test_validate_amount_returns_false_for_decimal():
    # We work in whole cents/pence — no floats allowed
    assert validate_amount(9.99) is False


def test_validate_amount_returns_false_for_none():
    assert validate_amount(None) is False


def test_validate_amount_returns_false_for_string():
    assert validate_amount("100") is False


# ── validate_currency ──────────────────────────────────────────────────────────

def test_validate_currency_returns_true_for_usd():
    assert validate_currency("usd") is True


def test_validate_currency_returns_false_when_too_short():
    assert validate_currency("us") is False


def test_validate_currency_returns_false_when_too_long():
    assert validate_currency("usdd") is False


def test_validate_currency_returns_false_for_empty_string():
    assert validate_currency("") is False


# ── validate_email ─────────────────────────────────────────────────────────────

def test_validate_email_returns_true_for_valid_email():
    assert validate_email("alice@example.com") is True


def test_validate_email_returns_false_when_missing_at_symbol():
    assert validate_email("aliceexample.com") is False


def test_validate_email_returns_false_for_empty_string():
    assert validate_email("") is False


# ── generate_id ───────────────────────────────────────────────────────────────

def test_generate_id_starts_with_given_prefix():
    result = generate_id("pay")
    assert result.startswith("pay_")


def test_generate_id_returns_different_value_each_time():
    # Two calls should never return the same ID
    assert generate_id("pay") != generate_id("pay")
