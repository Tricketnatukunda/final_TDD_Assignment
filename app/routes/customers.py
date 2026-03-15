# Task 4 — Routes: Customers
#
# Each function here handles one HTTP endpoint.
# The route calls the service, and the service does all the real work.
# If something goes wrong, it returns an appropriate error response.

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.services.payment_service import PaymentService
from app.repos.fake_payment_repo import FakePaymentRepo

router = APIRouter()
# Create a single service instance that all customer routes share
service = PaymentService(FakePaymentRepo())


@router.post("/customers", status_code=201)
async def create_customer(body: dict):
    """POST /customers — create a new customer."""
    name = body.get("name")
    email = body.get("email")

    # Basic validation before calling the service
    if not name or not email:
        return JSONResponse(status_code=400, content={"error": "name and email are required"})
    if len(name) > 100:
        return JSONResponse(status_code=400, content={"error": "Name too long"})

    try:
        customer = service.create_customer(name, email)
        return JSONResponse(status_code=201, content=customer)
    except ValueError as e:
        msg = str(e)
        # Duplicate emails get a 409 Conflict
        if "already exists" in msg:
            return JSONResponse(status_code=409, content={"error": msg})
        return JSONResponse(status_code=400, content={"error": msg})
    except Exception:
        return JSONResponse(status_code=500, content={"error": "Something went wrong"})


@router.get("/customers/{customer_id}")
async def get_customer(customer_id: str):
    """GET /customers/{customer_id} — fetch a customer by ID."""
    customer = service.get_customer(customer_id)
    if not customer:
        return JSONResponse(status_code=404, content={"error": "Customer not found"})
    return customer


@router.get("/customers/{customer_id}/payments")
async def get_customer_payments(customer_id: str):
    """GET /customers/{customer_id}/payments — list all payments for a customer."""
    customer = service.get_customer(customer_id)
    if not customer:
        return JSONResponse(status_code=404, content={"error": "Customer not found"})
    return service.get_payments_for_customer(customer_id)
