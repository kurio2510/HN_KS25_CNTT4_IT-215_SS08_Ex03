from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

app = FastAPI()

desks = [
    {"id": 1, "desk_number": "DSK-A-01", "zone": "Zone A - Quiet Space", "price_per_day": 150000.0, "status": "AVAILABLE"},
    {"id": 2, "desk_number": "DSK-B-02", "zone": "Zone B - Creative", "price_per_day": 200000.0, "status": "AVAILABLE"},
    {"id": 3, "desk_number": "DSK-C-03", "zone": "Zone C - Panoramic", "price_per_day": 250000.0, "status": "MAINTENANCE"}
]
bookings = [
    {"id": 1, "desk_id": 1, "customer_name": "Nguyen Van A", "booking_date": "2026-07-01", "payment_status": "PAID"}
]

class StatusAvaiable(str, Enum):
    AVAILABLE = "AVAILABLE"
    UNAVAILABLE = "UNAVAILABLE"
    MAINTENANCE = "MAINTENANCE"

class CreateDesk(BaseModel):
    id: int
    desk_number: str
    zone: str
    price_per_day: float = Field(gt=0)
    status: StatusAvaiable

class UpdateDesk(BaseModel):
    desk_number: Optional[str] = None
    zone: Optional[str] = None
    price_per_day: Optional[float] = Field(None, gt=0)
    status: Optional[StatusAvaiable] = None

class PaymentStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"

class CreateBooking(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: PaymentStatus


@app.post("/desks")
def create_desk(new_desk: CreateDesk):
    if any(d["id"] == new_desk.id for d in desks):
        raise HTTPException(status_code=409, detail="Id đã tồn tại")
    if any(d["desk_number"] == new_desk.desk_number for d in desks):
        raise HTTPException(status_code=400, detail="desk_number không được trùng lặp")
    desks.append(new_desk.model_dump())
    return {"status": "success", "data": new_desk.model_dump()}

@app.get("/desks")
def get_all_desks(zone_keyword: Optional[str] = None, max_price: Optional[float] = None):
    result = desks.copy()
    if zone_keyword:
        result = [d for d in result if zone_keyword.lower() in d["zone"].lower()]
    if max_price is not None:
        result = [d for d in result if d["price_per_day"] <= max_price]
    return {"status": "success", "data": result}

@app.get("/desks/{desk_id}")
def get_desk_by_id(desk_id: int):
    desk = next((d for d in desks if d["id"] == desk_id), None)
    if not desk:
        raise HTTPException(status_code=404, detail="Desk not found")
    return {"status": "success", "data": desk}

@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, new_data: UpdateDesk):
    desk = next((d for d in desks if d["id"] == desk_id), None)
    if not desk:
        raise HTTPException(status_code=404, detail="Desk not found")
    updated = new_data.model_dump(exclude_unset=True)
    if "desk_number" in updated and any(d["desk_number"] == updated["desk_number"] and d["id"] != desk_id for d in desks):
        raise HTTPException(status_code=400, detail="desk_number không được trùng lặp")
    desk.update(updated)
    return {"status": "success", "data": desk}

@app.delete("/desks/{desk_id}")
def delete_desk(desk_id: int):
    global desks
    if not any(d["id"] == desk_id for d in desks):
        raise HTTPException(status_code=404, detail="Desk not found")
    desks = [d for d in desks if d["id"] != desk_id]
    return {"status": "success"}


@app.post("/bookings")
def create_booking(new_booking: CreateBooking):
    desk = next((d for d in desks if d["id"] == new_booking.desk_id), None)
    if not desk:
        raise HTTPException(status_code=404, detail="Bàn làm việc không tồn tại")
    if desk["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Bàn làm việc không sẵn sàng cho thuê")
    if any(b["desk_id"] == new_booking.desk_id and b["booking_date"] == new_booking.booking_date for b in bookings):
        raise HTTPException(status_code=400, detail="Vị trí này đã có người đặt trong ngày")
    new_id = max([b["id"] for b in bookings]) + 1 if bookings else 1
    booking = new_booking.model_dump()
    booking["id"] = new_id
    bookings.append(booking)
    return {"status": "success", "data": booking}

@app.get("/bookings")
def get_all_bookings():
    return {"status": "success", "data": bookings}