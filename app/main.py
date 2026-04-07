from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import Product
import os

Base.metadata.create_all(bind=engine)

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/generate-bill-ui", response_class=HTMLResponse)
def generate_bill_ui(
    request: Request,
    email: str = Form(...),
    product_id: list[str] = Form(...),
    quantity: list[str] = Form(...),
    paid_amount: float = Form(...),
    d_500: int = Form(0),
    d_200: int = Form(0),
    d_100: int = Form(0),
    d_50: int = Form(0),
    d_20: int = Form(0),
    d_10: int = Form(0),
    db: Session = Depends(get_db)
):
    items = []
    total = 0
    total_tax = 0

    for pid, qty in zip(product_id, quantity):
        if not pid or not qty:
            continue

        product = db.query(Product).filter(Product.id == int(pid)).first()
        if not product:
            continue

        qty = int(qty)
        price = product.price * qty
        tax = price * (product.tax_percent / 100)
        total_price = price + tax

        items.append({
            "product_name": product.name,
            "quantity": qty,
            "unit_price": product.price,
            "price": price,
            "tax": tax,
            "total": total_price
        })

        total += price
        total_tax += tax

    net = total + total_tax
    rounded = int(net)

    balance = paid_amount - rounded

    # change calculation
    denominations = {
        500: d_500,
        200: d_200,
        100: d_100,
        50: d_50,
        20: d_20,
        10: d_10
    }

    change = {}
    for denom in sorted(denominations.keys(), reverse=True):
        count = int(balance // denom)
        if count > 0:
            change[denom] = count
            balance -= denom * count

    return templates.TemplateResponse("result.html", {
        "request": request,
        "email": email,
        "items": items,
        "total": total,
        "tax": total_tax,
        "rounded": rounded,
        "balance": balance,
        "change": change
    })