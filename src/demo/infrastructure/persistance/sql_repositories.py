from sqlalchemy.orm import Session
import uuid
from demo.domain.product import Product, ProductSku, ProductId
from demo.domain.order import Order, OrderId, OrderLine, OrderLineId, Money 
from demo.infrastructure.persistance.sql_models import ProductModel, OrderModel, OrderLineModel

class SqlProductRepository():
    def __init__(self, session: Session):
        self.session = session

    def get_by_sku(self, sku: ProductSku) -> Product:
        # WAŻNE: SQLite nie obsługuje objektów Python tylko proste typy
        # Musimy konwertować ProductSku object na string wartość
        # ProductSku(value='PROD-001') -> porównujemy z 'PROD-001'
        product = self.session.query(ProductModel).filter(ProductModel.sku == sku.value).first()
        
        if product is None:
            raise ValueError(f"Product with sku {sku} not found")

        return Product(
            events=[],
            id=ProductId(value=uuid.UUID(product.id)),  # product.id to już string
            sku=ProductSku(value=product.sku),
            name=product.name
        )

    def save(self, product: Product):
        # WAŻNE: SQLite nie obsługuje natywnego typu UUID
        # Musimy konwertować UUID object na string (36 znaków)
        # Przykład: UUID('ffb20699-f807-4287-9a31-20f9a02ca443') -> 'ffb20699-f807-4287-9a31-20f9a02ca443'
        self.session.add(ProductModel(
            id=str(product.id.value),  # Konwertujemy UUID na string
            sku=str(product.sku.value),
            name=product.name
        ))
        self.session.commit()

    def list(self, limit: int, offset: int) -> list[Product]:
        products = self.session.query(ProductModel).offset(offset).limit(limit).all()
        
        return [Product(
            events=[],
            id=ProductId(value=uuid.UUID(product.id)),
            sku=ProductSku(value=product.sku),
            name=product.name
        ) for product in products]


class SqlOrderRepository():
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: OrderId) -> Order:
        # Konwertujemy OrderId na string dla SQLite
        order = self.session.query(OrderModel).filter(OrderModel.id == str(id.value)).first()

        if order is None:
            raise ValueError(f"Order with id {id} not found")

        order_lines = {
            OrderLineId(value=uuid.UUID(ol.id)): OrderLine(
                id=OrderLineId(value=uuid.UUID(ol.id)),
                product_id=ProductId(value=uuid.UUID(ol.product_id)),
                product_name=ol.product_name,
                quantity=ol.quantity,
                unit_price=Money(value=ol.unit_price, currency="USD"),
            ) for ol in order.order_lines
        }

        return Order(
            events=[],
            id=OrderId(value=uuid.UUID(order.id)),
            order_lines=order_lines,
            shipping_price=Money(value=order.shipping_price, currency="USD"),
            total_price=Money(value=order.total_price, currency="USD") if order.total_price else None
        )

    def save(self, order: Order):
        # Konwertujemy wszystkie UUID na stringi dla SQLite
        self.session.add(OrderModel(
            id=str(order.id.value),  # Konwertujemy order ID
            order_lines=[OrderLineModel(
                id=str(ol.id.value),  # Konwertujemy order line ID
                product_id=str(ol.product_id.value),  # Konwertujemy product ID
                product_name=ol.product_name,
                quantity=ol.quantity,
                unit_price=ol.unit_price.value,
                total_price=ol.total_price.value if ol.total_price is not None else None
            ) for ol in order.order_lines.values()],
            shipping_price=order.shipping_price.value,
            total_price=order.total_price.value if order.total_price is not None else None
        ))
        self.session.commit()

    def list_by_product_id(self, product_id: ProductId) -> list[Order]:
        # WAŻNE: Unikamy problemu N+1 dzięki lazy="selectin"
        # lazy="selectin" w sql_models.py automatycznie ładuje order_lines
        # Zamiast wykonać 1 query na orders + N queries na order_lines
        # Robimy: 1 query na orders + 1 query na wszystkie order_lines
        
        # Pobieramy wszystkie zamówienia zawierające linię z danym product_id
        orders = self.session.query(OrderModel).filter(
            OrderModel.order_lines.any(OrderLineModel.product_id == str(product_id.value))
        ).all()
        
        # Konwertujemy OrderModel na Order domain obiekty
        result = []
        for order in orders:
            order_lines = {
                OrderLineId(value=uuid.UUID(ol.id)): OrderLine(
                    id=OrderLineId(value=uuid.UUID(ol.id)),
                    product_id=ProductId(value=uuid.UUID(ol.product_id)),
                    product_name=ol.product_name,
                    quantity=ol.quantity,
                    unit_price=Money(value=ol.unit_price, currency="USD"),
                ) for ol in order.order_lines
            }
            
            result.append(Order(
                events=[],
                id=OrderId(value=uuid.UUID(order.id)),
                order_lines=order_lines,
                shipping_price=Money(value=order.shipping_price, currency="USD"),
                total_price=Money(value=order.total_price, currency="USD") if order.total_price else None
            ))
        
        return result