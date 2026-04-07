# Billing System (FastAPI)

## Setup

pip install -r requirements.txt

## Run

uvicorn app.main:app --reload

## Features
- Product CRUD
- Billing calculation
- Denomination change
- Async email (background)
- Purchase history

## Sample API

POST /generate-bill

{
  "email": "test@gmail.com",
  "products": [
    {"product_id": 1, "quantity": 2}
  ],
  "paid_amount": 500,
  "denominations": {
    "500": 2,
    "100": 5,
    "50": 10
  }
}