import sqlite3
from datetime import datetime


class Product:

    def __init__(
        self,
        name: str,
        category: str,
        price: float,
        quantity: int,
        minimum_stock: int = 0,
        description: str = "",
        product_id: int | None = None,
        created_at: datetime | None = None,
    ) -> None:
        self.id = product_id
        self.name = name
        self.description = description
        self.category = category
        self.price = price
        self.quantity = quantity
        self.minimum_stock = minimum_stock
        self.created_at = created_at or datetime.now().replace(microsecond=0)

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("Quantity cannot be negative")
        self._quantity = value

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Product":
        return cls(
            name=row["name"],
            category=row["category"],
            price=row["price"],
            quantity=row["quantity"],
            minimum_stock=row["minimum_stock"],
            description=row["description"],
            product_id=row["id"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def __str__(self) -> str:
        return f"{self.name} ({self.quantity} in stock)"
