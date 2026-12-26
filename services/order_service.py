import os
import sqlite3
from datetime import date

import pandas as pd

from database import queries
from database.connection import get_connection
from models.inventory_transaction import InventoryTransaction, TransactionType
from models.order import Order, OrderStatus
from models.order_item import OrderItem
from schemas.order_schema import OrderCreate
from services.customer_service import CustomerService
from services.product_service import ProductService
from utils.exceptions import InsufficientStockError, InvalidOrderStatusError, OrderNotFoundError
from utils.logger import get_logger

logger = get_logger(__name__)


class OrderManager:

    def __init__(self) -> None:
        self.product_service = ProductService()
        self.customer_service = CustomerService()

    def create_order(self, data: OrderCreate) -> Order:
        with get_connection() as connection:
            self.customer_service.find_customer(connection, data.customer_id)
            order = Order(data.customer_id)

            for item_data in data.items:
                product = self.product_service.find_product(connection, item_data.product_id)
                if item_data.quantity > product.quantity:
                    raise InsufficientStockError(
                        f"Not enough stock for {product.name}: "
                        f"requested {item_data.quantity}, available {product.quantity}"
                    )
                queries.change_product_quantity(connection, product.id, -item_data.quantity)
                order.add_item(OrderItem.from_product(product, item_data.quantity))

            order.id = queries.insert_order(connection, order)
            for item in order.items:
                queries.insert_order_item(connection, order.id, item)
                queries.insert_transaction(
                    connection, InventoryTransaction(item.product_id, TransactionType.ORDER, item.quantity, f"Order #{order.id}")
                )
        logger.info(f"Order created: {order}")
        return order

    def get_orders(self, status: OrderStatus | None = None, order_date: date | None = None) -> list[Order]:
        with get_connection() as connection:
            return queries.get_orders(connection, status, order_date)

    def get_order(self, order_id: int) -> Order:
        with get_connection() as connection:
            return self.find_order(connection, order_id)

    def get_customer_orders(self, customer_id: int) -> list[Order]:
        with get_connection() as connection:
            self.customer_service.find_customer(connection, customer_id)
            return queries.get_orders_of_customer(connection, customer_id)

    def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        if new_status == OrderStatus.CANCELLED:
            return self.cancel_order(order_id)
        with get_connection() as connection:
            order = self.find_order(connection, order_id)
            self._check_status_change(order, new_status)
            queries.update_order_status(connection, order_id, new_status)
            order.status = new_status
        logger.info(f"Order status updated: {order}")
        return order

    def cancel_order(self, order_id: int) -> Order:
        with get_connection() as connection:
            order = self.find_order(connection, order_id)
            self._check_status_change(order, OrderStatus.CANCELLED)
            for item in order.items:
                queries.change_product_quantity(connection, item.product_id, item.quantity)
                queries.insert_transaction(
                    connection,
                    InventoryTransaction(item.product_id, TransactionType.CANCEL_ORDER, item.quantity, f"Cancel order #{order.id}"),
                )
            queries.update_order_status(connection, order_id, OrderStatus.CANCELLED)
            order.status = OrderStatus.CANCELLED
        logger.info(f"Order cancelled: {order}")
        return order

    def export_to_excel(self, file_path: str = "exports/orders.xlsx") -> str:
        orders = self.get_orders()
        rows = [
            {
                "id": order.id,
                "customer_id": order.customer_id,
                "items": len(order.items),
                "total_price": order.total_price,
                "status": order.status.value,
                "created_at": order.created_at.isoformat(sep=" "),
            }
            for order in orders
        ]
        os.makedirs("exports", exist_ok=True)
        pd.DataFrame(rows).to_excel(file_path, index=False)
        logger.info(f"Orders exported to {file_path}")
        return file_path

    def find_order(self, connection: sqlite3.Connection, order_id: int) -> Order:
        order = queries.get_order_by_id(connection, order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order

    def _check_status_change(self, order: Order, new_status: OrderStatus) -> None:
        if not Order.can_change_status(order.status, new_status):
            raise InvalidOrderStatusError(
                f"Cannot change order {order.id} from {order.status.value} to {new_status.value}"
            )
