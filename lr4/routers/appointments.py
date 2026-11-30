from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Appointment
from schemas import AppointmentCreate
from database import engine

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("", status_code=201)
def add_appointment(appointment: AppointmentCreate):
    with Session(engine) as session:                        # ← без autocommit
        # Проверка на занятость того же времени
        existing = session.scalars(
            select(Appointment).where(Appointment.time == appointment.time)
        ).all()
        if existing:
            raise HTTPException(status_code=409, detail="Время уже занято")

        db_appointment = Appointment(
            service_id=appointment.serviceId,
            day=appointment.date.day,
            month=appointment.date.month,
            year=appointment.date.year,
            time=appointment.time,
        )
        session.add(db_appointment)
        session.commit()
        session.refresh(db_appointment)
        return db_appointment