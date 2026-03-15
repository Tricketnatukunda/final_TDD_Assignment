# Task 4 + Task 5 — HTTP Route Tests
#
# These tests check the HTTP layer ONLY — not the business logic.
# We mock the service so that:
#   - tests never touch the database
#   - business rules are tested separately in test_payment_service.py
#
# Each endpoint gets:
#   ✅ success test  |  ❌ validation failure test  |  🔍 not-found test

import pytest
from unittest.mock import MagicMock, patch
from httpx import AsyncClient, ASGITransport


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture
def mock_service():
    """A mock that replaces the real service in all routes."""
    return MagicMock()


@pytest.fixture
async def client(mock_service):
    """
    An async HTTP test client.
    We patch the service object in every route module so our mock is used.
    """
    with patch("app.routes.customers.service", mock_service), \
         patch("app.routes.payments.service", mock_service), \
         patch("app.routes.refunds.service", mock_service):
        from app.main import app
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac, mock_service


# ── POST /customers ────────────────────────────────────────────────────────────

async def test_create_customer_returns_201_and_customer_data(client):
    ac, svc = client
    svc.create_customer.return_value = {"id": "cus_1", "name": "Alice", "email": "alice@example.com"}
    response = await ac.post("/customers", json={"name": "Alice", "email": "alice@example.com"})
    assert response.status_code == 201
    assert response.json()["id"] == "cus_1"


async def test_create_customer_returns_400_when_name_is_missing(client):
    ac, svc = client
    response = await ac.post("/customers", json={"email": "alice@example.com"})
    assert response.status_code == 400
    svc.create_customer.assert_not_called()   # service should never be reached


async def test_create_customer_returns_400_when_email_is_missing(client):
    ac, svc = client
    response = await ac.post("/customers", json={"name": "Alice"})
    assert response.status_code == 400
    svc.create_customer.assert_not_called()


async def test_create_customer_returns_400_when_name_is_too_long(client):
    ac, svc = client
    response = await ac.post("/customers", json={"name": "A" * 101, "email": "a@example.com"})
    assert response.status_code == 400


async def test_create_customer_returns_409_when_email_already_exists(client):
    ac, svc = client
    svc.create_customer.side_effect = ValueError("Email already exists")
    response = await ac.post("/customers", json={"name": "Alice2", "email": "alice@example.com"})
    assert response.status_code == 409


async def test_create_customer_returns_400_when_email_has_no_at_symbol(client):
    ac, svc = client
    svc.create_customer.side_effect = ValueError("Invalid email")
    response = await ac.post("/customers", json={"name": "Alice", "email": "aliceexample.com"})
    assert response.status_code == 400


async def test_get_customer_returns_404_for_unknown_id(client):
    ac, svc = client
    svc.get_customer.return_value = None
    response = await ac.get("/customers/cus_unknown")
    assert response.status_code == 404
    assert response.json() == {"error": "Customer not found"}


async def test_get_customer_payments_returns_404_for_unknown_customer(client):
    ac, svc = client
    svc.get_customer.return_value = None
    response = await ac.get("/customers/cus_unknown/payments")
    assert response.status_code == 404


# ── POST /payments ─────────────────────────────────────────────────────────────

async def test_create_payment_returns_201_and_pending_payment(client):
    ac, svc = client
    svc.create_payment.return_value = {
        "id": "pay_1", "customerId": "cus_1", "amount": 1000, "currency": "usd", "status": "pending"
    }
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": 1000, "currency": "usd"})
    assert response.status_code == 201
    assert response.json()["status"] == "pending"


async def test_create_payment_returns_400_when_amount_is_missing(client):
    ac, svc = client
    response = await ac.post("/payments", json={"customerId": "cus_1", "currency": "usd"})
    assert response.status_code == 400


async def test_create_payment_returns_400_when_currency_is_missing(client):
    ac, svc = client
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": 1000})
    assert response.status_code == 400


async def test_create_payment_returns_400_when_customer_id_is_missing(client):
    ac, svc = client
    response = await ac.post("/payments", json={"amount": 1000, "currency": "usd"})
    assert response.status_code == 400


async def test_create_payment_returns_500_when_service_raises_unexpected_error(client):
    ac, svc = client
    svc.create_payment.side_effect = Exception("DB exploded")
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": 1000, "currency": "usd"})
    assert response.status_code == 500
    assert response.json() == {"error": "Something went wrong"}


async def test_get_payment_returns_404_for_unknown_id(client):
    ac, svc = client
    svc.get_payment.return_value = None
    response = await ac.get("/payments/pay_unknown")
    assert response.status_code == 404


# ── POST /payments/:id/capture ─────────────────────────────────────────────────

async def test_capture_returns_200_and_succeeded_payment(client):
    ac, svc = client
    svc.capture.return_value = {"id": "pay_1", "status": "succeeded"}
    response = await ac.post("/payments/pay_1/capture")
    assert response.status_code == 200
    assert response.json()["status"] == "succeeded"


async def test_capture_returns_404_when_payment_is_unknown(client):
    ac, svc = client
    svc.capture.side_effect = ValueError("Payment not found")
    response = await ac.post("/payments/pay_unknown/capture")
    assert response.status_code == 404


async def test_capture_returns_409_when_payment_cannot_be_captured(client):
    ac, svc = client
    svc.capture.side_effect = ValueError("Cannot capture")
    response = await ac.post("/payments/pay_1/capture")
    assert response.status_code == 409


# ── POST /refunds ──────────────────────────────────────────────────────────────

async def test_create_refund_returns_201_and_refund_object(client):
    ac, svc = client
    svc.refund.return_value = {"id": "ref_1", "paymentId": "pay_1", "amount": 500, "status": "succeeded"}
    response = await ac.post("/refunds", json={"paymentId": "pay_1", "amount": 500})
    assert response.status_code == 201
    assert response.json()["id"] == "ref_1"


async def test_create_refund_returns_400_when_payment_id_is_missing(client):
    ac, svc = client
    response = await ac.post("/refunds", json={"amount": 500})
    assert response.status_code == 400


async def test_create_refund_returns_400_when_amount_is_missing(client):
    ac, svc = client
    response = await ac.post("/refunds", json={"paymentId": "pay_1"})
    assert response.status_code == 400


async def test_create_refund_returns_422_when_refund_exceeds_payment_amount(client):
    ac, svc = client
    svc.refund.side_effect = ValueError("Refund exceeds payment amount")
    response = await ac.post("/refunds", json={"paymentId": "pay_1", "amount": 9999})
    assert response.status_code == 422


async def test_create_refund_returns_500_when_service_raises_unexpected_error(client):
    ac, svc = client
    svc.refund.side_effect = Exception("Unexpected")
    response = await ac.post("/refunds", json={"paymentId": "pay_1", "amount": 500})
    assert response.status_code == 500


async def test_get_refund_returns_404_for_unknown_id(client):
    ac, svc = client
    svc.get_refund.return_value = None
    response = await ac.get("/refunds/ref_unknown")
    assert response.status_code == 404
    assert response.json() == {"error": "Refund not found"}


# ── Task 5: Boundary / Edge-case tests ────────────────────────────────────────

async def test_payment_amount_of_1_is_the_minimum_accepted(client):
    ac, svc = client
    svc.create_payment.return_value = {"id": "pay_1", "amount": 1, "status": "pending"}
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": 1, "currency": "usd"})
    assert response.status_code == 201


async def test_payment_amount_of_0_is_rejected(client):
    ac, svc = client
    svc.create_payment.side_effect = ValueError("Invalid amount")
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": 0, "currency": "usd"})
    assert response.status_code == 400


async def test_negative_payment_amount_is_rejected(client):
    ac, svc = client
    svc.create_payment.side_effect = ValueError("Invalid amount")
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": -1, "currency": "usd"})
    assert response.status_code == 400


async def test_decimal_payment_amount_is_rejected(client):
    ac, svc = client
    svc.create_payment.side_effect = ValueError("Invalid amount")
    response = await ac.post("/payments", json={"customerId": "cus_1", "amount": 9.99, "currency": "usd"})
    assert response.status_code == 400


async def test_full_refund_equal_to_payment_amount_succeeds(client):
    ac, svc = client
    svc.refund.return_value = {"id": "ref_1", "paymentId": "pay_1", "amount": 1000, "status": "succeeded"}
    response = await ac.post("/refunds", json={"paymentId": "pay_1", "amount": 1000})
    assert response.status_code == 201


async def test_refund_one_unit_over_payment_amount_is_rejected(client):
    ac, svc = client
    svc.refund.side_effect = ValueError("Refund exceeds payment amount")
    response = await ac.post("/refunds", json={"paymentId": "pay_1", "amount": 1001})
    assert response.status_code == 422


async def test_customer_name_of_100_chars_is_accepted(client):
    ac, svc = client
    name = "A" * 100
    svc.create_customer.return_value = {"id": "cus_1", "name": name, "email": "a@example.com"}
    response = await ac.post("/customers", json={"name": name, "email": "a@example.com"})
    assert response.status_code == 201


async def test_customer_name_of_101_chars_is_rejected(client):
    ac, svc = client
    response = await ac.post("/customers", json={"name": "A" * 101, "email": "a@example.com"})
    assert response.status_code == 400


async def test_get_all_payments_returns_200_and_a_list(client):
    ac, svc = client
    svc.get_all_payments.return_value = [{"id": "pay_1", "status": "pending"}]
    response = await ac.get("/payments")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


async def test_get_all_payments_returns_500_when_service_fails(client):
    ac, svc = client
    svc.get_all_payments.side_effect = Exception("DB down")
    response = await ac.get("/payments")
    assert response.status_code == 500
    assert response.json() == {"error": "Something went wrong"}
