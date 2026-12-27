from fastapi import FastAPI, Header
from pydantic import BaseModel
import uuid

app = FastAPI(title="Tomato Live")

orders = {}
idempotency = {}

class OrderCreate(BaseModel):
    restaurant_id: str
    items: list
    total: float
    lat: float
    lng: float

@app.get("/")
def home():
    return {"message": "Tomato Live is running"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/orders")
def create_order(data: OrderCreate, idempotency_key: str = Header(None, alias="Idempotency-Key")):
    if idempotency_key and idempotency_key in idempotency:
        return idempotency[idempotency_key]
    
    order = {
        "id": str(uuid.uuid4()),
        "restaurant_id": data.restaurant_id,
        "items": data.items,
        "total": data.total,
        "lat": data.lat,
        "lng": data.lng,
        "status": "PLACED"
    }
    orders[order["id"]] = order
    
    if idempotency_key:
        idempotency[idempotency_key] = order
        
    return order

@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    return orders.get(order_id, {"error": "order not found"})



class StatusUpdate(BaseModel):
    status: str

ALLOWED = {
    "PLACED": ["ACCEPTED", "CANCELLED"],
    "ACCEPTED": ["READY", "CANCELLED"],
    "READY": ["PICKED_UP"],
    "PICKED_UP": ["DELIVERED"],
    "DELIVERED": [],
    "CANCELLED": []
}

@app.post("/api/orders/{order_id}/status")
def update_status(order_id: str, data: StatusUpdate):
    order = orders.get(order_id)
    if not order:
        return {"error": {"code": "NOT_FOUND", "message": "order not found"}}
    
    if data.status not in ALLOWED[order["status"]]:
        return {"error": {"code": "INVALID_TRANSITION", "message": f"cannot go {order['status']} to {data.status}"}}
    
    order["status"] = data.status
    if data.status == "READY":
        dispatch_order(order)
    return order
import time

riders = {}

class LocationUpdate(BaseModel):
    lat: float
    lng: float

@app.post("/api/riders/{rider_id}/location")
def update_location(rider_id: str, data: LocationUpdate):
    riders[rider_id] = {
        "id": rider_id,
        "lat": data.lat,
        "lng": data.lng,
        "last_seen": time.time(),
        "online": True
    }
    return {"ok": True, "rider_id": rider_id}

@app.get("/api/riders/{rider_id}")
def get_rider(rider_id: str):
    rider = riders.get(rider_id)
    if not rider:
        return {"error": "rider not found"}
    if time.time() - rider["last_seen"] > 300:
        rider["online"] = False
    return rider

import math

offers = {}

def distance(lat1, lng1, lat2, lng2):
    return math.sqrt((lat1-lat2)**2 + (lng1-lng2)**2)

def dispatch_order(order):
    best = None
    best_dist = 999
    for rider in riders.values():
        if time.time() - rider["last_seen"] > 300:
            continue
        d = distance(order["lat"], order["lng"], rider["lat"], rider["lng"])
        if d < best_dist:
            best_dist = d
            best = rider
    if best:
        offer_id = str(uuid.uuid4())
        offers[offer_id] = {
            "offer_id": offer_id,
            "order_id": order["id"],
            "rider_id": best["id"],
            "status": "PENDING",
            "expires_at": time.time() + 300
        }
        order["rider_id"] = best["id"]

@app.get("/api/riders/{rider_id}/offers")
def get_offers(rider_id: str):
    result = []
    for o in offers.values():
        if o["rider_id"] == rider_id and o["status"] == "PENDING" and o["expires_at"] > time.time():
            result.append({"offer_id": o["offer_id"], "order_id": o["order_id"]})
    return {"offers": result}

@app.post("/api/riders/{rider_id}/offers/{offer_id}/accept")
def accept_offer(rider_id: str, offer_id: str):
    offer = offers.get(offer_id)
    if not offer or offer["status"] != "PENDING":
        return {"error": "offer not available"}
    if offer["expires_at"] < time.time():
        offer["status"] = "EXPIRED"
        return {"error": "offer expired"}
    offer["status"] = "ACCEPTED"
    return {"ok": True, "order_id": offer["order_id"]}