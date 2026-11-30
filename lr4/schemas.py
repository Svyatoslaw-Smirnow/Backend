from pydantic import BaseModel, Field


# ---------- Appointment ----------

class AppointmentDate(BaseModel):
    day: int = Field(ge=1, le=31)
    month: int = Field(ge=0, le=11)      # 0-индексный, как в JS
    year: int


class AppointmentCreate(BaseModel):
    serviceId: int = Field(gt=0)
    date: AppointmentDate
    time: str
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=5, max_length=30)
    comment: str = Field(default="", max_length=500)


# ---------- Category ----------

class CategoryResponse(BaseModel):
    id: int
    name: str
    servicesCount: int                   # ← с "s", как в ответе


# ---------- Service (Задание 1) ----------

class ServiceCreate(BaseModel):
    categoryId: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=100)
    desc: str = Field(min_length=1, max_length=100)
    duration: int = Field(ge=30, le=180)  # 30 мин … 3 часа
    price: float = Field(gt=0)


class ServiceResponse(BaseModel):
    id: int
    categoryId: int                      # ← добавил
    title: str
    desc: str
    duration: int
    price: float