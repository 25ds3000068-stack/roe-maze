from fastapi import FastAPI

app = FastAPI()

@app.get("/verify")
def verify():
    return {"code": "svc-bb9af946cc"}