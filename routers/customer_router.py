from fastapi import APIRouter

from models.customer import Customer
from models.order import Order
from schemas.customer_schema import CustomerCreate, CustomerResponse, CustomerUpdate
from schemas.order_schema import OrderResponse
from services.customer_service import CustomerService
from services.order_service import OrderManager

router = APIRouter(prefix="/customers", tags=["Customers"])
service = CustomerService()
order_manager = OrderManager()


@router.get("", response_model=list[CustomerResponse])
def get_customers() -> list[Customer]:
    return service.get_all_customers()


@router.get("/search", response_model=list[CustomerResponse])
def search_customers(name: str) -> list[Customer]:
    return service.search_customers(name)


@router.post("/import", response_model=list[CustomerResponse], status_code=201)
def import_customers(file_path: str = "data/sample_customers.json") -> list[Customer]:
    return service.import_from_json(file_path)


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int) -> Customer:
    return service.get_customer(customer_id)


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(data: CustomerCreate) -> Customer:
    return service.create_customer(data)


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, data: CustomerUpdate) -> Customer:
    return service.update_customer(customer_id, data)


@router.delete("/{customer_id}", status_code=204)
def delete_customer(customer_id: int) -> None:
    service.delete_customer(customer_id)


@router.get("/{customer_id}/orders", response_model=list[OrderResponse])
def get_customer_orders(customer_id: int) -> list[Order]:
    return order_manager.get_customer_orders(customer_id)
