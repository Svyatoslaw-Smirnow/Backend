from database import Base
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))


class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    desc: Mapped[str] = mapped_column(String(100))
    duration: Mapped[int]
    price: Mapped[float]                       # ← float, а не int
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))  # ← маленькая c
    image: Mapped[str | None] = mapped_column(String(200), nullable=True)


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"))  # ← "services.id"
    day: Mapped[int]
    month: Mapped[int]
    year: Mapped[int]
    time: Mapped[str] = mapped_column(String(5))