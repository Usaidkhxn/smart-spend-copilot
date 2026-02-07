# SmartSpend Copilot (MVP): Transaction Ingestion API (FastAPI + Postgres)

Upload bank/credit-card transaction CSVs and store them in Postgres with **basic normalization + deduplication**.  
This is the backend foundation for a “personal finance copilot” (categorization, merchants, budgets, insights).



## What it does
- **CSV upload → schema-flexible mapping** (date/description/amount variants supported)
- Normalizes: `txn_date (YYYY-MM-DD)`, `description`, `amount`
- **Duplicate prevention** using a stable transaction hash (`txn_hash`)
- Stores in Postgres + includes Alembic migrations
- Swagger UI for quick testing

## Tech Stack
- FastAPI, Pydantic
- SQLAlchemy, Alembic
- Postgres (Docker)
- Pandas (CSV parsing)

---

## API Endpoints
- `GET /health` → service health
- `POST /transactions/upload` → upload a `.csv`
- `GET /transactions?limit=50` → list most recent

### Upload contract (CSV)
Your CSV must include columns that map to:
- Date: `date`, `txn_date`, `transaction date`, `posted date`
- Description: `description`, `details`, `narration`, `merchant`, `name`
- Amount: `amount`, `amt`, `transaction amount`, `debit`, `credit`

Minimal recommended format:
```csv
date,description,amount
2026-01-01,STARBUCKS,-6.25
2026-01-02,UBER,-14.10
