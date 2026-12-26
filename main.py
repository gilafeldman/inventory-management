from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from database.database_setup import create_tables
from routers import customer_router, inventory_router, order_router, product_router, report_router
from utils.exceptions import AppError
from utils.logger import get_logger

logger = get_logger("main")

create_tables()

app = FastAPI(title="Inventory & Order Management System")

app.include_router(product_router.router)
app.include_router(customer_router.router)
app.include_router(order_router.router)
app.include_router(inventory_router.router)
app.include_router(report_router.router)


@app.exception_handler(AppError)
def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    logger.warning(f"{request.method} {request.url.path} - {error.status_code}: {error.message}")
    return JSONResponse(status_code=error.status_code, content={"detail": error.message})
