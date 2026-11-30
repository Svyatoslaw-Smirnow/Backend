from fastapi import FastAPI, HTTPException

from datetime import datetime, time as dt_time

app = FastAPI()


# ============================================================
# МОДЕЛИ
# ============================================================

class Category:
    def __init__(self, category_id: int, name: str):
        self.category_id = category_id
        self.name = name


class Master:
    def __init__(self, master_id: int, name: str, specialization: str):
        self.master_id = master_id
        self.name = name
        self.specialization = specialization


class Service:
    def __init__(self, service_id: int, name: str, price: float, category_id: int):
        self.service_id = service_id
        self.name = name
        self.price = price
        self.category_id = category_id  # к какой категории относится услуга


class Appointment:
    def __init__(
        self,
        id: int,
        client_name: str,
        master_id: int,
        service_id: int,
        time: str,
    ):
        self.id = id
        self.client_name = client_name
        self.master_id = master_id
        self.service_id = service_id
        self.time = time


# ============================================================
# «БАЗА ДАННЫХ»
# ============================================================

categories = {
    1: Category(1, "Стрижки и укладки"),
    2: Category(2, "Маникюр и педикюр"),
    3: Category(3, "Брови и ресницы"),
    4: Category(4, "Спа-процедуры"),
}

masters = {
    1: Master(1, "Анна Смирнова", "Парикмахер"),
    2: Master(2, "Мария Иванова", "Массажист"),
}

services = {
    1: Service(1, "Стрижка женская", 4500, 1),
    2: Service(2, "Укладка феном", 2800, 1),
    3: Service(3, "Кератиновое выпрямление", 8500, 1),
    4: Service(4, "Стрижка мужская", 3200, 1),
    5: Service(5, "Окрашивание тонирование", 5800, 1),
    6: Service(6, "Японский эстетический маникюр", 3200, 2),
    7: Service(7, "Комбинированный маникюр с покрытием", 3800, 2),
    8: Service(8, "Аппаратный премиум педикюр", 5500, 2),
    9: Service(9, "Укрепление ногтей и IBX-терапия", 1800, 2),
    10: Service(10, "Экспресс маникюр и педикюр в 4 руки", 7800, 2),
    11: Service(11, "Коррекция бровей воском", 1200, 3),
    12: Service(12, "Окрашивание бровей хной", 1800, 3),
    13: Service(13, "Ламинирование ресниц", 3500, 3),
    14: Service(14, "Ботокс для ресниц", 2800, 3),
    15: Service(15, "SPA-программа Релакс", 6500, 4),
    16: Service(16, "Обертывание шоколадное", 4200, 4),
    17: Service(17, "Пилинг тела с солями Мёртвого моря", 3800, 4),
    18: Service(18, "Массаж спины классический", 4500, 4),
}

appointments = []


# ============================================================
# ХЕЛПЕРЫ
# ============================================================

def get_master(master_id: int) -> Master | None:
    return masters.get(master_id)


def get_service(service_id: int) -> Service | None:
    return services.get(service_id)


def get_category(category_id: int) -> Category | None:
    return categories.get(category_id)


def count_services_in_category(category_id: int) -> int:
    """Сколько услуг относится к категории — пробегаем по всем services."""
    return sum(1 for s in services.values() if s.category_id == category_id)


def create_appointment(
    client_name: str,
    master_id: int,
    service_id: int,
    time: str,
) -> Appointment | None:
    master = get_master(master_id)
    service = get_service(service_id)
    if master is None or service is None:
        return None
    if not client_name or not client_name.strip() or not time:
        return None
    try:
        appointment_time = datetime.strptime(time, "%H:%M").time()
    except ValueError:
        return None
    if appointment_time < dt_time(8, 0) or appointment_time > dt_time(20, 0):
        return None
    appointment = Appointment(
        id=len(appointments) + 1,
        client_name=client_name,
        master_id=master.master_id,
        service_id=service.service_id,
        time=time,
    )
    appointments.append(appointment)
    return appointment


# ============================================================
# ЭНДПОИНТЫ
# ============================================================

@app.get("/")
def root():
    return {"message": "Salon API"}


# ---------- Категории (Задание 1 и 2) ----------

@app.get("/categories")
def list_categories():
    return [
        {
            "id": cat.category_id,
            "name": cat.name,
            "servicesCount": count_services_in_category(cat.category_id),
        }
        for cat in categories.values()
    ]


@app.get("/categories/{category_id}")
def get_category_endpoint(category_id: int):
    category = get_category(category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return {
        "id": category.category_id,
        "name": category.name,
        "servicesCount": count_services_in_category(category.category_id),
    }


# ---------- Мастера ----------

@app.get("/masters")
def list_masters():
    return [
        {
            "id": master.master_id,
            "name": master.name,
            "specialization": master.specialization,
        }
        for master in masters.values()
    ]


@app.get("/masters/{master_id}")
def get_master_endpoint(master_id: int):
    master = get_master(master_id)
    if master is None:
        raise HTTPException(status_code=404, detail="Master not found")
    return {
        "id": master.master_id,
        "name": master.name,
        "specialization": master.specialization,
    }


# ---------- Услуги ----------

@app.get("/services")
def list_services():
    return [
        {
            "id": service.service_id,
            "name": service.name,
            "price": service.price,
            "category_id": service.category_id,
        }
        for service in services.values()
    ]


@app.get("/services/{service_id}")
def get_service_endpoint(service_id: int):
    service = get_service(service_id)
    if service is None:
        raise HTTPException(status_code=404, detail="Service not found")
    return {
        "id": service.service_id,
        "name": service.name,
        "price": service.price,
        "category_id": service.category_id,
    }


# ---------- Записи ----------

@app.get("/appointments")
def list_appointments():
    return [
        {
            "id": appt.id,
            "client_name": appt.client_name,
            "master_id": appt.master_id,
            "service_id": appt.service_id,
            "time": appt.time,
        }
        for appt in appointments
    ]


@app.post("/appointments", status_code=201)
def add_appointment(data: dict):
    appointment = create_appointment(
        client_name=data["client_name"],
        master_id=data["master_id"],
        service_id=data["service_id"],
        time=data["time"],
    )
    if appointment is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid data: bad client_name, time, master or service",
        )
    return {
        "id": appointment.id,
        "client_name": appointment.client_name,
        "master_id": appointment.master_id,
        "service_id": appointment.service_id,
        "time": appointment.time,
    }