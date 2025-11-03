from demo.application.commands import CreateProductCommand, UpdateProductCommand, CreateOrderCommand, AddOrderLineCommand
from demo.domain.product import Product, ProductRepository, ProductId, ProductUpdatedEvent
from demo.domain.order import Order, OrderRepository, OrderId, OrderLine, OrderLineId
from demo.application.common import EventsBus, EventHandler
from demo.domain.common import Event
from uuid import uuid4
from demo.application.queries import GetProductsQuery
from demo.domain.product import ProductSku


class CreateProductHandler:
    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    def handle(self, command: CreateProductCommand) -> Product:
        product = Product(
            events=[],
            id=ProductId(value=uuid4()),
            sku=command.sku,
            name=command.name
        )
        self.product_repository.save(product)
        return product 

class UpdateProductHandler:

    def __init__(self, product_repository: ProductRepository, events_bus: EventsBus):
        self.product_repository = product_repository
        self.events_bus = events_bus
    def handle(self, command: UpdateProductCommand) -> Product:
        # Konwertujemy string sku na ProductSku value object
        product_sku = ProductSku(value=command.sku)
        product = self.product_repository.get_by_sku(product_sku)

        if product is None:
            raise ValueError(f"Product with sku {command.sku} not found")

        product.update_name(command.name)

        self.product_repository.save(product)

        events = product.get_events()

        for event in events:
            self.events_bus.publish(event)

        return product

class CreateOrderHandler:
    def __init__(self, order_repository: OrderRepository):
        self.order_repository = order_repository

    def handle(self, command: CreateOrderCommand) -> Order:
        order = Order(
            events=[],
            id=OrderId(value=uuid4()),
            order_lines=command.order_lines,
            shipping_price=command.shipping_price
        )
        self.order_repository.save(order)
        return order

class AddOrderLineHandler:
    def __init__(self, order_repository: OrderRepository, product_repository: ProductRepository):
        self.order_repository = order_repository
        self.product_repository = product_repository

    def handle(self, command: AddOrderLineCommand) -> Order:
        order = self.order_repository.get_by_id(command.order_id)

        if order is None:
            raise ValueError(f"Order with id {command.order_id} not found")

        product = self.product_repository.get_by_sku(command.product_sku)

        if product is None:
            raise ValueError(f"Product with sku {command.product_sku} not found")

        order.add_order_line(OrderLine(
            id=OrderLineId(value=uuid4()),
            product_id=product.id,
            product_name=product.name,
            quantity=command.quantity,
            unit_price=command.unit_price
        ))

        self.order_repository.save(order)
        return order

    
class ProductUpdatedEventHandler(EventHandler):
    def __init__(self, order_repository: OrderRepository, product_repository: ProductRepository):
        self.order_repository = order_repository
        self.product_repository = product_repository

    def handle(self, event: Event):
        # Castujemy Event na ProductUpdatedEvent żeby uzyskać dostęp do sku
        if not isinstance(event, ProductUpdatedEvent):
            raise ValueError(f"Expected ProductUpdatedEvent, got {type(event)}")
        
        product = self.product_repository.get_by_sku(event.sku)

        if product is None:
            raise ValueError(f"Product with sku {event.sku} not found")

        orders = self.order_repository.list_by_product_id(product.id)

        for order in orders:
            order.update_order_line(product.id, product.name)
            self.order_repository.save(order)


class GetProductsHandler:
    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    def handle(self, query: GetProductsQuery) -> list[Product]:
        return self.product_repository.list(query.limit, query.offset)