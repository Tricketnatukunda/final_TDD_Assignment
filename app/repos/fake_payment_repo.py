# Task 3 - Fake Repository (in-memory database)
#
# Instead of a real database, we store everything in Python dictionaries.
# This is called a "Fake" — it behaves like a real repo but lives only in memory.
# In a real project you would swap this out for a database-backed version.


class FakePaymentRepo:
    def __init__(self):
        # Three dictionaries act as our in-memory "tables"
        self._customers = {}   # { customer_id: customer_dict }
        self._payments = {}    # { payment_id: payment_dict }
        self._refunds = {}     # { refund_id: refund_dict }

    def clear(self):
        """Empty all data — useful to reset between tests."""
        self._customers.clear()
        self._payments.clear()
        self._refunds.clear()

    # ---------- Customer methods ----------

    def save_customer(self, customer: dict) -> dict:
        """Store a customer and return it."""
        self._customers[customer["id"]] = customer
        return customer

    def find_customer_by_id(self, customer_id: str) -> dict | None:
        """Look up a customer by their ID. Returns None if not found."""
        return self._customers.get(customer_id)

    def find_customer_by_email(self, email: str) -> dict | None:
        """Find a customer whose email matches. Returns None if not found."""
        for customer in self._customers.values():
            if customer["email"] == email:
                return customer
        return None

    # ---------- Payment methods ----------

    def save_payment(self, payment: dict) -> dict:
        """Store a payment and return it."""
        self._payments[payment["id"]] = payment
        return payment

    def find_payment_by_id(self, payment_id: str) -> dict | None:
        """Look up a payment by its ID. Returns None if not found."""
        return self._payments.get(payment_id)

    def find_payments_by_customer(self, customer_id: str) -> list[dict]:
        """Return all payments that belong to a given customer."""
        return [p for p in self._payments.values() if p["customerId"] == customer_id]

    # ---------- Refund methods ----------

    def save_refund(self, refund: dict) -> dict:
        """Store a refund and return it."""
        self._refunds[refund["id"]] = refund
        return refund

    def find_refund_by_id(self, refund_id: str) -> dict | None:
        """Look up a refund by its ID. Returns None if not found."""
        return self._refunds.get(refund_id)

    def find_refunds_by_payment(self, payment_id: str) -> list[dict]:
        """Return all refunds linked to a given payment."""
        return [r for r in self._refunds.values() if r["paymentId"] == payment_id]
