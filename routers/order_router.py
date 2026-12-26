from datetime import date

from fastapi import APIRouter

from models.order import Order, OrderStatus
from schemas.order_schema import OrderCreate, OrderResponse, OrderStatusUpdate
from services.order_service import OrderManager

router = APIRouter(prefix="/orders", tags=["Orders"])
manager = OrderManager()


@router.get("", response_model=list[OrderResponse])
def get_orders(status: OrderStatus | None = None, order_date: date | None = None) -> list[Order]:
    return manager.get_orders(status, order_date)


@router.get("/export")
def export_orders() -> dict[str, str]:
    return {"file": manager.export_to_excel()}


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int) -> Order:
    return manager.get_order(order_id)


@router.post("", response_model=OrderResponse, status_code=201)
def create_order(data: OrderCreate) -> Order:
    return manager.create_order(data)


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, data: OrderStatusUpdate) -> Order:
    return manager.update_status(order_id, data.status)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: int) -> Order:
    return manager.cancel_order(order_id)
