import sqlite3
from datetime import datetime

from utils.validators import is_valid_email


class Customer:

    def __init__(
        self,
        full_name: str,
        email: str,
        phone: str,
        customer_id: int | None = None,
        created_at: datetime | None = None,
    ) -> None:
        self.id = customer_id
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.created_at = created_at or datetime.now().replace(microsecond=0)

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if not is_valid_email(value):
            raise ValueError(f"Invalid email address: {value}")
        self._email = value

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Customer":
        return cls(
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            customer_id=row["id"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def __str__(self) -> str:
        return f"{self.full_name} <{self.email}>"
