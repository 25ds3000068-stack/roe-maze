from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from decimal import Decimal, ROUND_HALF_UP

app = FastAPI()

API_KEY = "key-2e412de84db8230ebb05"
orders = {}


def calculate_total(items, coupon=None):
    if not isinstance(items, list):
        raise ValueError("items must be a list")

    amount = Decimal("0")

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid item")

        qty = item.get("qty")
        price = item.get("price")

        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1:
            raise ValueError("Invalid qty")

        if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
            raise ValueError("Invalid price")

        if item.get("sku") != "ketchup":
            amount += Decimal(str(price)) * qty

    if coupon == "ROE85":
        amount *= Decimal("0.85")

    if items:
        amount += Decimal("20")

    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def authorized(request):
    return request.headers.get("X-Api-Key") == API_KEY


@app.get("/verify")
def verify():
    return {"code": "svc-bb9af946cc"}


@app.post("/total")
async def total(request: Request):
    if not authorized(request):
        return JSONResponse(status_code=401, content={"error": "Unauthorized"})

    try:
        data = await request.json()

        if not isinstance(data, dict) or "items" not in data:
            raise ValueError("items must be a list")

        amount = calculate_total(data["items"], data.get("coupon"))
        return {"total": amount}

    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e) or "Invalid JSON"})


@app.post("/orders")
async def create_order(request: Request):
    if not authorized(request):
        return JSONResponse(status_code=401, content={"error": "Unauthorized"})

    try:
        data = await request.json()

        if not isinstance(data, dict) or "order_id" not in data or "items" not in data:
            raise ValueError("Invalid order")

        order_id = data["order_id"]

        if not isinstance(order_id, str) or not order_id:
            raise ValueError("Invalid order_id")

        amount = calculate_total(data["items"], data.get("coupon"))

        if order_id in orders:
            return JSONResponse(
                status_code=200,
                content={"order_id": order_id, "total": orders[order_id]}
            )

        orders[order_id] = amount

        return JSONResponse(
            status_code=201,
            content={"order_id": order_id, "total": amount}
        )

    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e) or "Invalid JSON"})


@app.get("/orders/summary")
def order_summary(request: Request):
    if not authorized(request):
        return JSONResponse(status_code=401, content={"error": "Unauthorized"})

    return {
        "count": len(orders),
        "revenue": sum(orders.values())
    }
