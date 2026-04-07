from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import BillRequest
from app.services.billing_service import calculate_bill, calculate_change
from app.services.email_service import send_email
from app.models import Purchase, PurchaseItem

router = APIRouter()

@router.post("/generate-bill")
def generate_bill(data: BillRequest, bg: BackgroundTasks, db: Session = Depends(get_db)):
    
    items, total, tax, net, rounded = calculate_bill(data.products, db)

    if data.paid_amount < rounded:
        raise HTTPException(status_code=400, detail="Insufficient payment")

    balance = data.paid_amount - rounded
    change = calculate_change(balance, data.denominations)

    purchase = Purchase(customer_email=data.email)
    db.add(purchase)
    db.commit()
    db.refresh(purchase)

    for item in data.products:
        db.add(PurchaseItem(
            purchase_id=purchase.id,
            product_id=item.product_id,
            quantity=item.quantity
        ))

    db.commit()

    bg.add_task(send_email, data.email, {"total": rounded})

    return {
        "items": items,
        "total": total,
        "tax": tax,
        "net": net,
        "rounded": rounded,
        "balance": balance,
        "change": change
    }


@router.get("/purchases/{email}")
def get_purchases(email: str, db: Session = Depends(get_db)):
    return db.query(Purchase).filter(Purchase.customer_email == email).all()