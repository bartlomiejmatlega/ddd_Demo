import fastapi
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from demo.application.queries import GetProductsQuery
from demo.application.handlers import GetProductsHandler, UpdateProductHandler, CreateOrderHandler
from demo.infrastructure.persistance.sql_repositories import SqlProductRepository, SqlOrderRepository
from demo.infrastructure.settings import settings
from demo.presentation.api.schema import (
    ListProductsResponse, ProductResponse, ProductRequest, UpdateProductRequest,
    OrderResponse, CreateOrderRequest, OrderLineResponse
)
from demo.application.commands import CreateProductCommand, UpdateProductCommand, CreateOrderCommand
from demo.domain.product import ProductSku
from demo.application.handlers import CreateProductHandler
from demo.domain.order import OrderLine, OrderLineId, Money
from uuid import uuid4

def get_session() -> Session:
    engine = create_engine(
        settings.database_url,
        echo=settings.sql_echo
    )
    SessionLocal = sessionmaker(bind=engine)
    session: Session = SessionLocal()
    return session




app = fastapi.FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, World!"}

@app.get("/products")
def get_products(offset: int = 0, limit: int = 10, session: Session = Depends(get_session)) -> ListProductsResponse:
    try:
        product_repository = SqlProductRepository(session)
        query = GetProductsQuery(offset=offset, limit=limit)
        products = GetProductsHandler(product_repository).handle(query)

        return ListProductsResponse(
            products=[
                ProductResponse(
                    id=product.id.value, 
                    sku=product.sku.value, 
                    name=product.name
                ) for product in products
            ]
        )
        
    finally:
        session.close()


@app.post("/products")
def create_product(request: ProductRequest, session: Session = Depends(get_session)) -> ProductResponse:
    try:
        product_repository = SqlProductRepository(session)

        command = CreateProductCommand(sku=ProductSku(value=request.sku), name=request.name)
        product = CreateProductHandler(product_repository).handle(command)
        
        return ProductResponse(id=product.id.value, sku=product.sku.value, name=product.name)
    finally:
        session.close()

@app.put("/products/{sku}")
def update_product(sku: str, request: UpdateProductRequest, session: Session = Depends(get_session)) -> ProductResponse:
    try:
        product_repository = SqlProductRepository(session)
        
        # UpdateProductCommand przyjmuje string, handler konwertuje na ProductSku
        command = UpdateProductCommand(
            sku=sku,
            name=request.name
        )
        
        from demo.application.common import EventsBus
        events_bus = EventsBus()
        
        product = UpdateProductHandler(
            product_repository, 
            events_bus=events_bus
        ).handle(command)
        
        return ProductResponse(id=product.id.value, sku=product.sku.value, name=product.name)
    finally:
        session.close()


@app.post("/orders")
def create_order(request: CreateOrderRequest, session: Session = Depends(get_session)) -> OrderResponse:
    """
    Endpoint do tworzenia nowego zamówienia
    
    Proces:
    1. Pobieramy produkty z bazy po SKU
    2. Budujemy OrderLine obiekty
    3. Tworzymy Order przez handler
    4. Zwracamy odpowiedź
    
    Uwaga: order_lines w request to dict[sku -> {quantity, unit_price}]
    Musimy go skonwertować na dict[OrderLineId -> OrderLine] dla domain
    """
    try:
        product_repository = SqlProductRepository(session)
        order_repository = SqlOrderRepository(session)
        
        # Konwertujemy request.order_lines do domeny
        # request.order_lines: dict[sku_string -> OrderLineRequest]
        # Potrzebujemy: dict[OrderLineId -> OrderLine]
        
        order_lines_dict = {}
        
        for sku, order_line_req in request.order_lines.items():
            # Pobieramy produkt z bazy po SKU
            product = product_repository.get_by_sku(ProductSku(value=sku))
            
            # Tworzymy OrderLine z danymi produktu
            order_line = OrderLine(
                id=OrderLineId(value=uuid4()),
                product_id=product.id,
                product_name=product.name,
                quantity=order_line_req.quantity,
                unit_price=Money(value=order_line_req.unit_price, currency="USD")
            )
            
            # Dodajemy do słownika - klucz to OrderLineId
            order_lines_dict[order_line.id] = order_line
        
        # Tworzymy komendę create order
        command = CreateOrderCommand(
            order_lines=order_lines_dict,
            shipping_price=Money(value=request.shipping_price, currency="USD")
        )
        
        # Handler tworzy order i zapisuje do bazy
        order = CreateOrderHandler(order_repository).handle(command)
        
        # Konwertujemy response - order_lines ze słownika na listę
        order_lines_response = [
            OrderLineResponse(
                id=ol.id.value,
                product_id=ol.product_id.value,
                product_name=ol.product_name,
                quantity=ol.quantity,
                unit_price=ol.unit_price.value,
                total_price=ol.total_price.value if ol.total_price else None
            ) for ol in order.order_lines.values()
        ]
        
        return OrderResponse(
            id=order.id.value,
            order_lines=order_lines_response,
            shipping_price=order.shipping_price.value,
            total_price=order.total_price.value if order.total_price else None
        )
    finally:
        session.close()
