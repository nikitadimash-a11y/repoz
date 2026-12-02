import os
import time
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import Integer, String, create_engine, select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


class Equipment(Base):
    __tablename__ = "equipment"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    inventory_number: Mapped[str] = mapped_column(String(50), unique=True)
    status: Mapped[str] = mapped_column(String(20), default="available")


Status = Literal["available", "in_use", "in_repair"]


class EquipmentIn(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["Проектор Epson"])
    inventory_number: str = Field(min_length=1, max_length=50, examples=["INV-1001"])
    status: Status = "available"


class EquipmentOut(EquipmentIn):
    id: int
    model_config = {"from_attributes": True}


SEED = [
    {"name": "Проектор BenQ", "inventory_number": "INV-0001", "status": "available"},
    {"name": "Ноутбук Lenovo", "inventory_number": "INV-0002", "status": "in_use"},
    {"name": "Принтер HP LaserJet", "inventory_number": "INV-0003", "status": "in_repair"},
]


def init_db():
    for attempt in range(1, 31):
        try:
            Base.metadata.create_all(engine)
            break
        except OperationalError:
            print(f"База данных ещё не готова, попытка {attempt}/30", flush=True)
            time.sleep(2)
    with Session(engine) as s:
        if s.scalar(select(Equipment.id).limit(1)) is None:
            s.add_all([Equipment(**row) for row in SEED])
            s.commit()
            print("Добавлены стартовые записи оборудования", flush=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="College Equipment API", version="1.0", lifespan=lifespan)


def get_or_404(s: Session, equipment_id: int) -> Equipment:
    item = s.get(Equipment, equipment_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return item


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/equipment", response_model=list[EquipmentOut])
def list_equipment():
    with Session(engine) as s:
        return s.scalars(select(Equipment).order_by(Equipment.id)).all()


@app.get("/equipment/{equipment_id}", response_model=EquipmentOut)
def get_equipment(equipment_id: int):
    with Session(engine) as s:
        return get_or_404(s, equipment_id)


@app.post("/equipment", response_model=EquipmentOut, status_code=201)
def create_equipment(data: EquipmentIn):
    with Session(engine) as s:
        item = Equipment(**data.model_dump())
        s.add(item)
        try:
            s.commit()
        except IntegrityError:
            raise HTTPException(status_code=409, detail="Inventory number already exists")
        s.refresh(item)
        return item


@app.put("/equipment/{equipment_id}", response_model=EquipmentOut)
def update_equipment(equipment_id: int, data: EquipmentIn):
    with Session(engine) as s:
        item = get_or_404(s, equipment_id)
        for key, value in data.model_dump().items():
            setattr(item, key, value)
        try:
            s.commit()
        except IntegrityError:
            raise HTTPException(status_code=409, detail="Inventory number already exists")
        s.refresh(item)
        return item


@app.delete("/equipment/{equipment_id}", status_code=204)
def delete_equipment(equipment_id: int):
    with Session(engine) as s:
        item = get_or_404(s, equipment_id)
        s.delete(item)
        s.commit()
    return Response(status_code=204)
