import sqlite3
from datetime import datetime
from enum import Enum


class TransactionType(str, Enum):
    STOCK_IN = "STOCK_IN"
    STOCK_OUT = "STOCK_OUT"
    ORDER = "ORDER"
    CANCEL_ORDER = "CANCEL_ORDER"


class InventoryTransaction:

    def __init__(
        self,
        product_id: int | None,
        transaction_type: TransactionType,
        quantity: int,
        description: str,
        transaction_id: int | None = None,
        created_at: datetime | None = None,
    ) -> None:
        self.id = transaction_id
        self.product_id = product_id
        self.transaction_type = transaction_type
        self.quantity = quantity
        self.description = description
        self.created_at = created_at or datetime.now().replace(microsecond=0)

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "InventoryTransaction":
        return cls(
            product_id=row["product_id"],
            transaction_type=TransactionType(row["transaction_type"]),
            quantity=row["quantity"],
            description=row["description"],
            transaction_id=row["id"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
