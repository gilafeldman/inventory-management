import sqlite3

from models.product import Product


class OrderItem:

    def __init__(self, product_id: int | None, product_name: str, quantity: int, unit_price: float) -> None:
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> float:
        return round(self.quantity * self.unit_price, 2)

    @classmethod
    def from_product(cls, product: Product, quantity: int) -> "OrderItem":
        return cls(product.id, product.name, quantity, product.price)

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "OrderItem":
        return cls(row["product_id"], row["product_name"], row["quantity"], row["unit_price"])
