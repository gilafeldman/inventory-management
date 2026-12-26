import json
import sqlite3

from database import queries
from database.connection import get_connection
from models.customer import Customer
from schemas.customer_schema import CustomerCreate, CustomerUpdate
from utils.exceptions import ConflictError, CustomerNotFoundError, InvalidDataError
from utils.logger import get_logger

logger = get_logger(__name__)


class CustomerService:

    def create_customer(self, data: CustomerCreate) -> Customer:
        with get_connection() as connection:
            customer = self._add_customer(connection, data)
        logger.info(f"Customer created: {customer}")
        return customer

    def get_all_customers(self) -> list[Customer]:
        with get_connection() as connection:
            return queries.get_all_customers(connection)

    def get_customer(self, customer_id: int) -> Customer:
        with get_connection() as connection:
            return self.find_customer(connection, customer_id)

    def search_customers(self, name: str) -> list[Customer]:
        with get_connection() as connection:
            return queries.search_customers(connection, name)

    def update_customer(self, customer_id: int, data: CustomerUpdate) -> Customer:
        with get_connection() as connection:
            customer = self.find_customer(connection, customer_id)
            try:
                for field, value in data.model_dump(exclude_none=True).items():
                    setattr(customer, field, value)
            except ValueError as error:
                raise InvalidDataError(str(error))
            self._check_email_is_free(connection, customer.email, customer_id)
            queries.update_customer(connection, customer)
        logger.info(f"Customer updated: {customer}")
        return customer

    def delete_customer(self, customer_id: int) -> None:
        with get_connection() as connection:
            self.find_customer(connection, customer_id)
            if queries.count_orders_of_customer(connection, customer_id) > 0:
                raise ConflictError(f"Customer {customer_id} has orders and cannot be deleted")
            queries.delete_customer(connection, customer_id)
        logger.info(f"Customer {customer_id} deleted")

    def import_from_json(self, file_path: str) -> list[Customer]:
        if not file_path.endswith(".json"):
            raise InvalidDataError("The file must be a JSON file")
        try:
            with open(file_path, encoding="utf-8") as file:
                records = json.load(file)
        except FileNotFoundError:
            raise InvalidDataError(f"File not found: {file_path}")
        except json.JSONDecodeError:
            raise InvalidDataError("The file is not a valid JSON file")
        if not isinstance(records, list) or not records:
            raise InvalidDataError("The file must contain a list of customers")

        customers = []
        with get_connection() as connection:
            for number, record in enumerate(records, start=1):
                try:
                    data = CustomerCreate(**record)
                except (ValueError, TypeError):
                    raise InvalidDataError(f"Invalid customer data in customer number {number}")
                customers.append(self._add_customer(connection, data))
        logger.info(f"{len(customers)} customers imported from {file_path}")
        return customers

    def find_customer(self, connection: sqlite3.Connection, customer_id: int) -> Customer:
        customer = queries.get_customer_by_id(connection, customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {customer_id} not found")
        return customer

    def _add_customer(self, connection: sqlite3.Connection, data: CustomerCreate) -> Customer:
        try:
            customer = Customer(**data.model_dump())
        except ValueError as error:
            raise InvalidDataError(str(error))
        self._check_email_is_free(connection, customer.email)
        customer.id = queries.insert_customer(connection, customer)
        return customer

    def _check_email_is_free(self, connection: sqlite3.Connection, email: str, customer_id: int | None = None) -> None:
        existing_customer = queries.get_customer_by_email(connection, email)
        if existing_customer is not None and existing_customer.id != customer_id:
            raise ConflictError(f"A customer with the email {email} already exists")
