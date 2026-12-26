from fastapi import APIRouter

from models.product import Product
from schemas.product_schema import ProductResponse
from services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])
service = ReportService()


@router.get("/summary")
def get_summary() -> dict:
    return service.get_summary()


@router.get("/top-products")
def get_top_products() -> dict:
    return service.get_top_products()


@router.get("/monthly-sales")
def get_monthly_sales() -> dict[str, float]:
    return service.get_monthly_sales()


@router.get("/categories")
def get_sales_by_category() -> dict[str, float]:
    return service.get_sales_by_category()


@router.get("/low-stock", response_model=list[ProductResponse])
def get_low_stock_products() -> list[Product]:
    return service.get_low_stock_products()


@router.post("/charts")
def create_charts() -> dict[str, list[str]]:
    return {"files": service.create_charts()}


@router.get("/export")
def export_sales_report() -> dict[str, str]:
    return {"file": service.export_sales_report()}
