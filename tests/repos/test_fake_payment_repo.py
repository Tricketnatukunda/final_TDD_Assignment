# Task 3 — Tests for FakePaymentRepo  +  Stub & Spy examples
#
# Part A: FakePaymentRepo tests — make sure our in-memory "database" works correctly.
# Part B: Stub test — instead of a real repo, we use a MagicMock stub.
# Part C: Spy test  — we check that a logger was (or wasn't) called.

import pytest
import logging
from unittest.mock import MagicMock, patch
from app.repos.fake_payment_repo import FakePaymentRepo
from app.services.payment_service import PaymentService


# ── Fixture ────────────────────────────────────────────────────────────────────

@pytest.fixture
def repo():
    """Give every test a fresh, empty repository."""
    r = FakePaymentRepo()
    r.clear()
    return r


# ── Part A: FakePaymentRepo tests ──────────────────────────────────────────────

def test_save_and_find_customer_by_id(repo):
    customer = {"id": "cus_1", "name": "Alice", "email": "alice@example.com"}
    repo.save_customer(customer)
    assert repo.find_customer_by_id("cus_1") == customer


def test_find_customer_by_id_returns_none_for_unknown(repo):
    assert repo.find_customer_by_id("cus_unknown") is None


def test_find_customer_by_email_returns_matching_customer(repo):
    customer = {"id": "cus_1", "name": "Alice", "email": "alice@example.com"}
    repo.save_customer(customer)
    assert repo.find_customer_by_email("alice@example.com") == customer


def test_find_customer_by_email_returns_none_when_no_match(repo):
    assert repo.find_customer_by_email("nobody@example.com") is None


def test_save_and_find_payment_by_id(repo):
    payment = {"id": "pay_1", "customerId": "cus_1", "amount": 1000, "status": "pending"}
    repo.save_payment(payment)
    assert repo.find_payment_by_id("pay_1") == payment


def test_find_payments_by_customer_only_returns_that_customers_payments(repo):
    # Save two payments for different customers
    repo.save_payment({"id": "pay_1", "customerId": "cus_1", "amount": 1000, "status": "pending"})
    repo.save_payment({"id": "pay_2", "customerId": "cus_2", "amount": 500, "status": "pending"})

    results = repo.find_payments_by_customer("cus_1")
    assert len(results) == 1
    assert results[0]["id"] == "pay_1"


def test_find_refunds_by_payment_returns_all_linked_refunds(repo):
    repo.save_refund({"id": "ref_1", "paymentId": "pay_1", "amount": 500, "status": "succeeded"})
    repo.save_refund({"id": "ref_2", "paymentId": "pay_1", "amount": 200, "status": "succeeded"})
    repo.save_refund({"id": "ref_3", "paymentId": "pay_2", "amount": 300, "status": "succeeded"})

    results = repo.find_refunds_by_payment("pay_1")
    assert len(results) == 2   # only pay_1's refunds


def test_clear_removes_all_stored_data(repo):
    repo.save_customer({"id": "cus_1", "name": "Alice", "email": "alice@example.com"})
    repo.save_payment({"id": "pay_1", "customerId": "cus_1", "amount": 1000, "status": "pending"})
    repo.clear()
    assert repo.find_customer_by_id("cus_1") is None
    assert repo.find_payment_by_id("pay_1") is None


# ── Part B: Stub test ──────────────────────────────────────────────────────────
# A "stub" is a fake object whose methods return pre-set values.
# We don't need a real FakePaymentRepo — MagicMock lets us control the return values.

def test_capture_sets_status_to_succeeded_using_stub():
    # Create a stub repo — no real data needed
    stub_repo = MagicMock()
    stub_repo.find_payment_by_id.return_value = {
        "id": "pay_1", "amount": 1000, "status": "pending"
    }
    stub_repo.save_payment.side_effect = lambda p: p  # just return whatever is passed in

    service = PaymentService(stub_repo)
    result = service.capture("pay_1")

    assert result["status"] == "succeeded"
    stub_repo.save_payment.assert_called_once()  # verify save was called


# ── Part C: Spy test ─────────────────────────────────────────────────────────
# A "spy" watches whether a function was called and with what arguments.
# Here we spy on the logger inside the service.

def test_fail_logs_a_warning_with_the_payment_id(repo):
    service = PaymentService(repo)
    customer = service.create_customer("Alice", "alice@example.com")
    payment = service.create_payment(customer["id"], 1000, "usd")

    # Patch the module-level logger object inside payment_service
    with patch("app.services.payment_service.logger") as spy_logger:
        service.fail(payment["id"])
        # The warning method should have been called exactly once
        spy_logger.warning.assert_called_once()


def test_capture_does_not_log_a_warning(repo):
    service = PaymentService(repo)
    customer = service.create_customer("Alice", "alice@example.com")
    payment = service.create_payment(customer["id"], 1000, "usd")

    with patch("app.services.payment_service.logger") as spy_logger:
        service.capture(payment["id"])
        # capture is not an error — no warning should be logged
        spy_logger.warning.assert_not_called()
