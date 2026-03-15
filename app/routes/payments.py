# Task 4 — Routes: Payments
#
# Handles creating, capturing, failing, and fetching payments via HTTP.

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.services.payment_service import PaymentService
from app.repos.fake_payment_repo import FakePaymentRepo

router = APIRouter()
service = PaymentService(FakePaymentRepo())


@router.post("/payments", status_code=201)
async def create_payment(body: dict | None = None):
    """POST /payments — charge a customer (creates a pending payment)."""
    if not body:
        return JSONResponse(status_code=400, content={"error": "Request body required"})

    customer_id = body.get("customerId")
    amount = body.get("amount")
    currency = body.get("currency")

    if customer_id is None or amount is None or currency is None:
        return JSONResponse(status_code=400, content={"error": "customerId, amount and currency are required"})

    # Guard against an empty currency string before calling the service
    if not currency:
        return JSONResponse(status_code=400, content={"error": "Invalid currency"})

    try:
        payment = service.create_payment(customer_id, amount, currency)
        return JSONResponse(status_code=201, content=payment)
    except ValueError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/payments")
async def get_payments():
    """GET /payments — list all payments."""
    try:
        return service.get_all_payments()
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/payments/{payment_id}")
async def get_payment(payment_id: str):
    """GET /payments/{payment_id} — fetch a single payment."""
    payment = service.get_payment(payment_id)
    if not payment:
        return JSONResponse(status_code=404, content={"error": "Payment not found"})
    return payment


@router.post("/payments/{payment_id}/capture")
async def capture_payment(payment_id: str):
    """POST /payments/{payment_id}/capture — mark a payment as succeeded."""
    try:
        payment = service.capture(payment_id)
        return payment
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            return JSONResponse(status_code=404, content={"error": msg})
        return JSONResponse(status_code=409, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.post("/payments/{payment_id}/fail")
async def fail_payment(payment_id: str):
    """POST /payments/{payment_id}/fail — mark a payment as failed."""
    try:
        payment = service.fail(payment_id)
        return payment
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            return JSONResponse(status_code=404, content={"error": msg})
        return JSONResponse(status_code=409, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})
