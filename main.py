from fastapi import FastAPI

app = FastAPI()

@app.get("/verify")
def verify():
    return {"code": "svc-bb9af946cc"}


@app.post("/total")
def total(data: dict):
    items = data.get("items", [])

    amount = sum(
        item["price"] * item["qty"]
        for item in items
        if item.get("sku") != "ketchup"
    )

    if items:
        amount += 20

    return {"total": amount}
