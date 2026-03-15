# app/main.py
#
# This is the entry point of the FastAPI application.
# It creates the app, registers all the routers, and defines a global error handler.

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from app.routes import customers, payments, refunds

# Create the FastAPI application
app = FastAPI(
    title="Payments API",
    version="1.0.0",
    description="Fake payment server — TDD training project",
)

# Register all route groups
app.include_router(customers.router)
app.include_router(payments.router)
app.include_router(refunds.router)


@app.get("/")
async def home():
    """A simple health-check endpoint so you know the server is running."""
    return {"message": "Payments API is running"}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    """Catch any unhandled error and return a generic 500 response."""
    return JSONResponse(status_code=500, content={"error": "Something went wrong"})
