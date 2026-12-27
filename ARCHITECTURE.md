# Architecture

FastAPI app in main.py with in-memory storage.

## Flow
1. Customer creates an order with an Idempotency-Key.
2. Restaurant moves the order PLACED -> ACCEPTED -> READY.
3. On READY, nearby online riders with a fresh location get an offer.
4. First rider to accept wins. Other offers are cancelled.

## Rules
- Duplicate Idempotency-Key returns the same order.
- Offers expire after 30 seconds.
- Rider location must be less than 5 minutes old.
- Only one rider can accept an order.
