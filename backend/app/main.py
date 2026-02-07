from fastapi import FastAPI
from app.api.transactions import router as transactions_router

app = FastAPI(title="SmartSpend API", version="0.1.0")

app.include_router(transactions_router)

@app.get("/")
def root():
    return {"app": "SmartSpend API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "ok"}
