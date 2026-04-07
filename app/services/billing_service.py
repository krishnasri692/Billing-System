from app.models import Product

def calculate_bill(products_data, db):
    total = 0
    total_tax = 0
    items = []

    for item in products_data:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise Exception("Product not found")

        if product.stock < item.quantity:
            raise Exception("Insufficient stock")

        price = product.price * item.quantity
        tax = price * (product.tax_percent / 100)

        total += price
        total_tax += tax

        items.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": item.quantity,
            "unit_price": product.price,
            "price": price,
            "tax": tax,
            "total": price + tax
        })

        product.stock -= item.quantity

    net = total + total_tax
    rounded = round(net)

    return items, total, total_tax, net, rounded


def calculate_change(balance, denominations):
    result = {}
    for denom in sorted(denominations.keys(), reverse=True):
        count = min(balance // denom, denominations[denom])
        result[denom] = int(count)
        balance -= denom * count
    return result