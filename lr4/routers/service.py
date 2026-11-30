from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Service, Category, Appointment
from schemas import ServiceCreate, ServiceResponse
from database import engine

router = APIRouter(prefix="/services", tags=["services"])


# ---------- Задание 2: создание услуги ----------

@router.post("", status_code=201, response_model=ServiceResponse)
def create_service(data: ServiceCreate):
    with Session(engine) as session:
        # Категория должна существовать
        category = session.get(Category, data.categoryId)
        if category is None:
            raise HTTPException(status_code=404, detail="Category not found")

        service = Service(
            title=data.title,
            desc=data.desc,
            duration=data.duration,
            price=data.price,
            category_id=data.categoryId,
        )
        session.add(service)
        session.commit()
        session.refresh(service)
        return service


# ---------- Старый GET /services/{id}/slots ----------

def time_to_minutes(value: str) -> int:
    hours, minutes = map(int, value.split(":"))
    return hours * 60 + minutes


def minutes_to_time(value: int) -> str:
    hours = value // 60
    minutes = value % 60
    return f"{hours:02d}:{minutes:02d}"


@router.get("/{service_id}/slots")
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