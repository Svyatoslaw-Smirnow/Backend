from datetime import datetime, time as dt_time


# ============================================================
# МОДЕЛИ
# ============================================================

class Master:
    def __init__(self, master_id: int, name: str, specialization: str):
        self.master_id = master_id
        self.name = name
        self.specialization = specialization

    def __repr__(self):
        return f"Master(id={self.master_id}, name={self.name!r}, spec={self.specialization!r})"


class Service:
    def __init__(self, service_id: int, name: str, price: float):
        self.service_id = service_id
        self.name = name
        self.price = price

    def __repr__(self):
        return f"Service(id={self.service_id}, name={self.name!r}, price={self.price})"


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

    def __repr__(self):
        return (
            f"Appointment(id={self.id}, client={self.client_name!r}, "
            f"master_id={self.master_id}, service_id={self.service_id}, time={self.time!r})"
        )


# ============================================================
# «БАЗА ДАННЫХ» — теперь с человеческими данными
# ============================================================

masters = {
    1: Master(1, "Анна Смирнова", "Парикмахер"),
    2: Master(2, "Мария Иванова", "Массажист"),
}

services = {
    1: Service(1, "Стрижка женская", 4500),
    2: Service(2, "Укладка феном", 2800),
    3: Service(3, "Массаж спины", 3000),
}

appointments = []


# ============================================================
# ХЕЛПЕРЫ
# ============================================================

def get_master(master_id: int) -> Master | None:
    return masters.get(master_id)


def get_service(service_id: int) -> Service | None:
    return services.get(service_id)


# ============================================================
# СОЗДАНИЕ ЗАПИСИ
# ============================================================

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
# ДЕМОНСТРАЦИЯ
# ============================================================

if __name__ == "__main__":
    print("=== Мастера ===")
    for m in masters.values():
        print(f"  {m.master_id}: {m.name} — {m.specialization}")

    print("\n=== Услуги ===")
    for s in services.values():
        print(f"  {s.service_id}: {s.name} — {s.price} ₽")

    print("\n=== Создаём запись ===")
    appt = create_appointment("Иванова А.А.", 1, 1, "10:00")
    if appt:
        master = get_master(appt.master_id)
        service = get_service(appt.service_id)
        print(f"  Клиент:  {appt.client_name}")
        print(f"  Мастер:  {master.name} ({master.specialization})")
        print(f"  Услуга:  {service.name} — {service.price} ₽")
        print(f"  Время:   {appt.time}")

    print("\n=== Некорректное время ===")
    bad = create_appointment("Сидорова А.А.", 1, 1, "00:00")
    print(f"  Результат: {bad}")   # None
    print(f"  Всего записей: {len(appointments)}")