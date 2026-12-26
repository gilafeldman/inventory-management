from fastapi import APIRouter, Query

from models.inventory_transaction import InventoryTransaction
from models.product import Product
from schemas.product_schema import InventoryTransactionResponse, ProductResponse
from services.inventory_service import InventoryManager

router = APIRouter(prefix="/inventory", tags=["Inventory"])
manager = InventoryManager()


@router.get("", response_model=list[ProductResponse])
def get_inventory() -> list[Product]:
    return manager.get_inventory()


@router.get("/out-of-stock", response_model=list[ProductResponse])
def get_out_of_stock_products() -> list[Product]:
    return manager.get_out_of_stock_products()


@router.get("/below-minimum", response_model=list[ProductResponse])
def get_below_minimum_products() -> list[Product]:
    return manager.get_below_minimum_products()


@router.get("/transactions", response_model=list[InventoryTransactionResponse])
def get_transactions() -> list[InventoryTransaction]:
    return manager.get_transactions()


@router.post("/{product_id}/add", response_model=ProductResponse)
def add_stock(product_id: int, quantity: int = Query(gt=0)) -> Product:
    return manager.add_stock(product_id, quantity)


@router.post("/{product_id}/remove", response_model=ProductResponse)
def remove_stock(product_id: int, quantity: int = Query(gt=0)) -> Product:
    return manager.remove_stock(product_id, quantity)
