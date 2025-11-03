from sqlalchemy import String, ForeignKey, Integer, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from uuid import uuid4


# WAŻNE: Tworzymy JEDNĄ bazę dla wszystkich modeli
# SQLAlchemy 2.0 wymaga tego - nie możemy mieć każdego modelu z osobną DeclarativeBase
class Base(DeclarativeBase):
    """
    Wspólna klasa bazowa dla wszystkich modeli ORM.
    Każdy model (ProductModel, OrderLineModel, OrderModel) musi od niej dziedzczyć.
    Metadata z tej bazy będzie użyta przez Alembica do generowania migracji.
    """
    pass


class ProductModel(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    sku: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)


class OrderLineModel(Base):
    __tablename__ = "order_lines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    order_id: Mapped[str] = mapped_column(String(36), ForeignKey("orders.id"), nullable=False)
    product_id: Mapped[str] = mapped_column(String(36), ForeignKey("products.id"), nullable=False)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
    # Dodajemy relację powrotną do Order
    order: Mapped["OrderModel"] = relationship(back_populates="order_lines")


class OrderModel(Base):
    __tablename__ = "orders"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    order_lines: Mapped[list[OrderLineModel]] = relationship(back_populates="order", cascade="all, delete-orphan", lazy="selectin")
    shipping_price: Mapped[float] = mapped_column(Float, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
