# Task 2 - PaymentService
#
# This is the "business logic" layer. It decides:
#   - What counts as a valid payment
#   - What statuses a payment can move through
#   - When to allow or reject a refund
#
# It NEVER touches the database directly. Instead it uses a "repo" object
# (dependency injection), which makes it easy to test with a FakePaymentRepo.

import logging
from app.utils.validators import validate_amount, validate_currency, validate_email, generate_id

# Module-level logger — imported at the top so tests can spy on it easily
logger = logging.getLogger(__name__)

# Payment statuses — stored as simple strings
STATUS_PENDING = "pending"
STATUS_SUCCEEDED = "succeeded"
STATUS_FAILED = "failed"


class PaymentService:
    def __init__(self, repo):
        # The repo is injected — we don't care if it's a real DB or a fake
        self.repo = repo

    # ------------------------------------------------------------------ #
    #  Task 2 — Customer operations
    # ------------------------------------------------------------------ #

    def create_customer(self, name: str, email: str) -> dict:
        """
        Create a new customer.
        Raises ValueError if name is empty, email is invalid, or email is already used.
        """
        if not name or not name.strip():
            raise ValueError("Name is required")
        if not validate_email(email):
            raise ValueError("Invalid email")
        if self.repo.find_customer_by_email(email):
            raise ValueError("Email already exists")

        customer = {
            "id": generate_id("cus"),
            "name": name,
            "email": email,
        }
        return self.repo.save_customer(customer)

    def get_customer(self, customer_id: str) -> dict | None:
        """Return a customer by ID, or None if not found."""
        return self.repo.find_customer_by_id(customer_id)

    # ------------------------------------------------------------------ #
    #  Task 2 — Payment operations
    # ------------------------------------------------------------------ #

    def create_payment(self, customer_id: str, amount, currency: str) -> dict:
        """
        Charge a customer — creates a payment in 'pending' status.
        Raises ValueError for unknown customer, bad amount, or bad currency.
        """
        if not self.repo.find_customer_by_id(customer_id):
            raise ValueError("Customer not found")
        if not validate_amount(amount):
            raise ValueError("Invalid amount")
        if not validate_currency(currency):
            raise ValueError("Invalid currency")

        payment = {
            "id": generate_id("pay"),
            "customerId": customer_id,
            "amount": amount,
            "currency": currency,
            "status": STATUS_PENDING,
        }
        return self.repo.save_payment(payment)

    def capture(self, payment_id: str) -> dict:
        """
        Mark a pending payment as succeeded.
        Raises ValueError if not found or already captured/failed.
        """
        payment = self._get_payment_or_raise(payment_id)
        if payment["status"] != STATUS_PENDING:
            raise ValueError("Cannot capture")
        payment["status"] = STATUS_SUCCEEDED
        return self.repo.save_payment(payment)

    def fail(self, payment_id: str) -> dict:
        """
        Mark a pending payment as failed.
        Raises ValueError if not found or not in pending status.
        """
        payment = self._get_payment_or_raise(payment_id)
        if payment["status"] != STATUS_PENDING:
            raise ValueError("Cannot fail")
        logger.warning(f"Payment {payment_id} is being marked as failed.")
        payment["status"] = STATUS_FAILED
        return self.repo.save_payment(payment)

    def get_payment(self, payment_id: str) -> dict | None:
        """Return a payment by ID, or None if not found."""
        return self.repo.find_payment_by_id(payment_id)

    def get_all_payments(self) -> list[dict]:
        """Return every payment stored in the repo."""
        return list(self.repo._payments.values())

    def get_payments_for_customer(self, customer_id: str) -> list[dict]:
        """Return all payments that belong to a customer."""
        return self.repo.find_payments_by_customer(customer_id)

    # ------------------------------------------------------------------ #
    #  Task 2 — Refund operations
    # ------------------------------------------------------------------ #

    def refund(self, payment_id: str, amount) -> dict:
        """
        Refund part or all of a succeeded payment.
        Raises ValueError if payment not found, is pending, is failed,
        or the refund amount exceeds what was paid.
        """
        payment = self._get_payment_or_raise(payment_id)

        # Only succeeded payments can be refunded
        if payment["status"] == STATUS_PENDING:
            raise ValueError("Cannot refund a pending payment")
        if payment["status"] == STATUS_FAILED:
            raise ValueError("Cannot refund a failed payment")

        # Make sure we don't refund more than the original amount
        existing_refunds = self.repo.find_refunds_by_payment(payment_id)
        already_refunded = sum(r["amount"] for r in existing_refunds)
        if already_refunded + amount > payment["amount"]:
            raise ValueError("Refund exceeds payment amount")

        refund = {
            "id": generate_id("ref"),
            "paymentId": payment_id,
            "amount": amount,
            "status": STATUS_SUCCEEDED,
        }
        return self.repo.save_refund(refund)

    def get_refund(self, refund_id: str) -> dict | None:
        """Return a refund by ID, or None if not found."""
        return self.repo.find_refund_by_id(refund_id)

    # ------------------------------------------------------------------ #
    #  Private helpers
    # ------------------------------------------------------------------ #

    def _get_payment_or_raise(self, payment_id: str) -> dict:
        """Fetch a payment, raising ValueError if it doesn't exist."""
        payment = self.repo.find_payment_by_id(payment_id)
        if not payment:
            raise ValueError("Payment not found")
        return payment
