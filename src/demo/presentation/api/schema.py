from pydantic import BaseModel
import uuid

class ProductResponse(BaseModel):
    id: uuid.UUID
    sku: str
    name: str

class ListProductsResponse(BaseModel):
    products: list[ProductResponse]


class ProductRequest(BaseModel):
    sku: str
    name: str


class UpdateProductRequest(BaseModel):
    name: str


class OrderLineResponse(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    quantity: int
    unit_price: float
    total_price: float | None = None


class OrderResponse(BaseModel):
    id: uuid.UUID
    order_lines: list[OrderLineResponse]
    shipping_price: float
    total_price: float | None = None


class OrderLineRequest(BaseModel):
    quantity: int
    unit_price: float


class CreateOrderRequest(BaseModel):
    # Słownik mapping product_sku -> OrderLineRequest
    # Przykład: {"PROD-001": {"quantity": 5, "unit_price": 99.99}}
    order_lines: dict[str, OrderLineRequest]
    shipping_price: float