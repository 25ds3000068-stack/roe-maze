from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

@app.get("/verify")
def verify():
    return {"code": "svc-bb9af946cc"}


@app.post("/total")
async def total(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON"}
        )

    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        return JSONResponse(
            status_code=400,
            content={"error": "items must be a list"}
        )

    items = data["items"]
    amount = 0

    for item in items:
        if not isinstance(item, dict):
            return JSONResponse(
                status_code=400,
                content={"error": "Invalid item"}
            )

        qty = item.get("qty")
        price = item.get("price")

        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1:
            return JSONResponse(
                status_code=400,
                content={"error": "qty must be a whole number of at least 1"}
            )

        if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
            return JSONResponse(
                status_code=400,
                content={"error": "price must be non-negative"}
            )

        if item.get("sku") != "ketchup":
            amount += price * qty

    if items:
        amount += 20

    return {"total": amount}
