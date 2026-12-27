# Food Delivery Dispatch

Food delivery order and rider dispatch API built with FastAPI.

## Live Demo
Add /docs to the live link to try the API.

## Run Locally
pip install -r requirements.txt
uvicorn main:app --reload

Then open http://127.0.0.1:8000/docs

## Main Endpoints
- POST /api/orders - create order, needs Idempotency-Key header
- POST /api/orders/{order_id}/status - ACCEPTED, then READY
- POST /api/riders/{rider_id}/location - update rider location
- GET /api/riders/{rider_id}/offers - see offers
- POST /api/riders/{rider_id}/offers/{offer_id}/accept - accept offer

## Notes
- Duplicate Idempotency-Key returns the same order.
- Offers expire after 30 seconds.
- See ARCHITECTURE.md for the design.
