import sqlite3
from datetime import datetime
from enum import Enum

from models.order_item import OrderItem


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


ALLOWED_STATUS_CHANGES: dict[OrderStatus, list[OrderStatus]] = {
    OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
    OrderStatus.CONFIRMED: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
    OrderStatus.SHIPPED: [OrderStatus.DELIVERED, OrderStatus.CANCELLED],
    OrderStatus.DELIVERED: [],
    OrderStatus.CANCELLED: [],
}


class Order:

    def __init__(
        self,
        customer_id: int,
        status: OrderStatus = OrderStatus.PENDING,
        order_id: int | None = None,
        created_at: datetime | None = None,
    ) -> None:
        self.id = order_id
        self.customer_id = customer_id
        self.status = status
        self.created_at = created_at or datetime.now().replace(microsecond=0)
        self.items: list[OrderItem] = []

    def add_item(self, item: OrderItem) -> None:
        self.items.append(item)

    @property
    def total_price(self) -> float:
        return round(sum(item.subtotal for item in self.items), 2)

    @staticmethod
    def can_change_status(current_status: OrderStatus, new_status: OrderStatus) -> bool:
        return new_status in ALLOWED_STATUS_CHANGES[current_status]

    @classmethod
    def from_row(cls, row: sqlite3.Row, items: list[OrderItem]) -> "Order":
        order = cls(
            customer_id=row["customer_id"],
            status=OrderStatus(row["status"]),
            order_id=row["id"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
        order.items = items
        return order

    def __str__(self) -> str:
        return f"Order #{self.id} - {self.total_price} NIS ({self.status.value})"
