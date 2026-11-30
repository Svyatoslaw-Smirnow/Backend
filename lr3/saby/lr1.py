from fastapi import FastAPI, HTTPException
from datetime import datetime
from sqlalchemy import create_engine, String, Integer, ForeignKey, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session


# ============================================================
# БАЗА ДАННЫХ
# ============================================================

DATABASE_URL = "sqlite:///salon.db"


class Base(DeclarativeBase):
    pass


# ---------- Задание 1: модель Master ----------

class Master(Base):
    __tablename__ = "masters"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    specialization: Mapped[str] = mapped_column(String(100))


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))


class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    desc: Mapped[str] = mapped_column(String(200))
    duration: Mapped[int]
    price: Mapped[int]
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    image: Mapped[str | None] = mapped_column(String(200), nullable=True)


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    client_name: Mapped[str] = mapped_column(String(100))
    master_id: Mapped[int] = mapped_column(ForeignKey("masters.id"))
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"))
    day: Mapped[int]
    month: Mapped[int]
    year: Mapped[int]
    time: Mapped[str] = mapped_column(String(5))


app = FastAPI()
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(engine)


# ============================================================
# СИД НАЧАЛЬНЫХ ДАННЫХ
# ============================================================
# Один раз при пустой таблице — заполняем данными из задания.
# Если запустить повторно, ничего не произойдёт (проверка на count == 0).

def seed_masters():
    with Session(engine) as session:
        if session.scalar(select(func.count(Master.id))) == 0:
            session.add_all([
                Master(name="Анна", specialization="Парикмахер"),
                Master(name="Мария", specialization="Визажист"),
            ])
            session.commit()


seed_masters()


# ============================================================
# ЭНДПОИНТЫ ДЛЯ МАСТЕРОВ (Задание 2)
# ============================================================

def master_to_dict(master: Master) -> dict:
    return {
        "id": master.id,
        "name": master.name,
        "specialization": master.specialization,
    }


@app.get("/masters")
def get_masters(specialization: str | None = None):
    """
    GET /masters — все мастера.
    GET /masters?specialization=Парикмахер — только указанной специализации.
    """
    with Session(engine) as session:
        statement = select(Master)
        if specialization is not None:
            statement = statement.where(Master.specialization == specialization)
        masters = session.scalars(statement).all()
        return [master_to_dict(m) for m in masters]


@app.get("/masters/{master_id}")
def get_master_endpoint(master_id: int):
    """
    GET /masters/{id} — один мастер по id.
    404, если не найден.
    """
    with Session(engine) as session:
        master = session.get(Master, master_id)
        if master is None:
            raise HTTPException(status_code=404, detail="Master not found")
        return master_to_dict(master)


# ============================================================
# ОСТАЛЬНЫЕ ЭНДПОИНТЫ (исправленные)
# ============================================================

@app.get("/")
def root():
    return {"message": "Salon API"}


# ---------- Категории ----------

@app.get("/categories")
def get_categories():
    with Session(engine) as session:
        categories = session.scalars(select(Category)).all()
        result = []
        for category in categories:
            services_count = session.scalar(
                select(func.count(Service.id)).where(
                    Service.category_id == category.id
                )
            )
            result.append({
                "id": category.id,
                "name": category.name,
                "servicesCount": services_count,
            })
        return result


@app.get("/categories/{category_id}")
def get_category_endpoint(category_id: int):
    with Session(engine) as session:
        category = session.get(Category, category_id)
        if category is None:
            raise HTTPException(status_code=404, detail="Category not found")
        services_count = session.scalar(
            select(func.count(Service.id)).where(
                Service.category_id == category.id
            )
        )
        return {
            "id": category.id,
            "name": category.name,
            "servicesCount": services_count,
        }


@app.get("/categories/{category_id}/services")
def get_category_services(category_id: int):
    with Session(engine) as session:
        category = session.get(Category, category_id)
        if category is None:
            raise HTTPException(status_code=404, detail="Категория не найдена")
        services = session.scalars(
            select(Service).where(Service.category_id == category_id)
        ).all()
        return services


# ---------- Услуги ----------

@app.get("/services")
def get_services():
    with Session(engine) as session:
        services = session.scalars(select(Service)).all()
        return services


@app.get("/services/{service_id}")
def get_service_endpoint(service_id: int):
    with Session(engine) as session:
        service = session.get(Service, service_id)
        if service is None:
            raise HTTPException(status_code=404, detail="Service not found")
        return service


# ---------- Слоты ----------

def time_to_minutes(value: str) -> int:
    hours, minutes = map(int, value.split(":"))
    return hours * 60 + minutes


def minutes_to_time(value: int) -> str:
    hours = value // 60
    minutes = value % 60
    return f"{hours:02d}:{minutes:02d}"


@app.get("/services/{service_id}/slots")
def get_service_slots(
    service_id: int,
    day: int | None = None,
    month: int | None = None,
    year: int | None = None,
):
    if day is None or month is None or year is None:
        raise HTTPException(
            status_code=400,
            detail="Требуются параметры day, month, year",
        )

    with Session(engine) as session:
        service = session.get(Service, service_id)
        if service is None:
            raise HTTPException(status_code=404, detail="Service not found")

        work_start = 10 * 60
        work_end = 18 * 60
        step = 30

        bookings = session.execute(
            select(Appointment, Service)
            .join(Service, Appointment.service_id == Service.id)
            .where(
                Appointment.day == day,
                Appointment.month == month,
                Appointment.year == year,
            )
        ).all()

        slots = []
        for slot_start in range(work_start, work_end - service.duration + 1, step):
            slot_end = slot_start + service.duration
            available = True
            for booking, booked_service in bookings:
                booking_start = time_to_minutes(booking.time)
                booking_end = booking_start + booked_service.duration
                if slot_start < booking_end and slot_end > booking_start:
                    available = False
                    break
            slots.append({
                "time": minutes_to_time(slot_start),
                "available": available,
            })

        return {
            "date": {"day": day, "month": month, "year": year},
            "slots": slots,
        }


# ---------- Записи ----------

@app.get("/appointments")
def get_appointments():
    with Session(engine) as session:
        appointments = session.scalars(select(Appointment)).all()
        return appointments


@app.post("/appointments", status_code=201)
def add_appointment(data: dict):
    with Session(engine) as session:
        # Проверка на занятость мастера
        occupied = session.scalar(
            select(func.count(Appointment.id)).where(
                Appointment.master_id == data["master_id"],
                Appointment.day == data["day"],
                Appointment.month == data["month"],
                Appointment.year == data["year"],
                Appointment.time == data["time"],
            )
        )
        if occupied:
            raise HTTPException(status_code=409, detail="Time is already occupied")

        appointment = Appointment(
            client_name=data["client_name"],
            master_id=data["master_id"],
            service_id=data["service_id"],
            day=data["day"],
            month=data["month"],
            year=data["year"],
            time=data["time"],
        )
        session.add(appointment)
        session.commit()
        session.refresh(appointment)
        return appointment