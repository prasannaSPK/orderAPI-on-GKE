from itertools import count
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

app = FastAPI()
orders = {}
next_id = count(1)


class OrderCreate(BaseModel):
    item: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    email: EmailStr


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/orders", status_code=201)
def create_order(payload: OrderCreate):
    order_id = next(next_id)
    order = {"id": order_id, **payload.model_dump(), "status": "pending"}
    orders[order_id] = order
    return order


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = orders.get(order_id)    # None if the id doesn't exist
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order