from fastapi import FastAPI

from database import engine, Base
from routers import categories, appointments, service

app = FastAPI()

# Создать таблицы (если их ещё нет)
Base.metadata.create_all(engine)

# Подключить роутеры
app.include_router(categories.router)
app.include_router(appointments.router)
app.include_router(service.router)


@app.get("/")
def root():
    return {"message": "Salon API"}