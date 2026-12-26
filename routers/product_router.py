from typing import Literal

from fastapi import APIRouter

from models.product import Product
from schemas.product_schema import ProductCreate, ProductResponse, ProductUpdate
from services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])
service = ProductService()


@router.get("", response_model=list[ProductResponse])
def get_products(sort_by: Literal["price", "quantity"] | None = None) -> list[Product]:
    return service.get_all_products(sort_by)


@router.get("/search", response_model=list[ProductResponse])
def search_products(
    name: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[Product]:
    return service.search_products(name, category, min_price, max_price)


@router.get("/low-stock", response_model=list[ProductResponse])
def get_low_stock_products() -> list[Product]:
    return service.get_low_stock_products()


@router.get("/export")
def export_products() -> dict[str, str]:
    return {"file": service.export_to_csv()}


@router.post("/import", response_model=list[ProductResponse], status_code=201)
def import_products(file_path: str = "data/sample_products.csv") -> list[Product]:
    return service.import_from_csv(file_path)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int) -> Product:
    return service.get_product(product_id)


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(data: ProductCreate) -> Product:
    return service.create_product(data)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, data: ProductUpdate) -> Product:
    return service.update_product(product_id, data)


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int) -> None:
    service.delete_product(product_id)
