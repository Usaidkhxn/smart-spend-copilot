import hashlib
import io

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.transaction import Transaction

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/upload")
async def upload_transactions(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    contents = await file.read()

    # Read CSV safely
    try:
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {e}")

    # --- Minimal flexible column mapping (MVP) ---
    normalized_cols = {c.strip().lower(): c for c in df.columns}

    def pick(*names):
        for n in names:
            if n in normalized_cols:
                return normalized_cols[n]
        return None

    col_date = pick("date", "txn_date", "transaction date", "posted date")
    col_desc = pick("description", "details", "narration", "merchant", "name")
    col_amt = pick("amount", "amt", "transaction amount", "debit", "credit")

    if not col_date or not col_desc or not col_amt:
        raise HTTPException(
            status_code=400,
            detail=f"CSV must include columns for date/description/amount. Found: {list(df.columns)}",
        )

    # Clean + normalize
    df = df[[col_date, col_desc, col_amt]].copy()
    df.columns = ["txn_date", "description", "amount"]

    df["txn_date"] = pd.to_datetime(
        df["txn_date"],
        errors="coerce",
        infer_datetime_format=True,
    ).dt.strftime("%Y-%m-%d")

    df["description"] = df["description"].astype(str).str.strip()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    df = df.dropna(subset=["amount", "txn_date", "description"])

    inserted = 0
    skipped = 0

    for _, r in df.iterrows():
        raw = f"{r['txn_date']}|{r['description']}|{r['amount']}"
        txn_hash = hashlib.sha256(raw.encode()).hexdigest()

        exists = db.query(Transaction).filter_by(txn_hash=txn_hash).first()
        if exists:
            skipped += 1
            continue

        t = Transaction(
            txn_date=r["txn_date"],
            description=r["description"],
            amount=float(r["amount"]),
            txn_hash=txn_hash,
            source="upload",
        )
        db.add(t)
        inserted += 1

    db.commit()

    return {"inserted": inserted, "skipped_duplicates": skipped}


@router.get("")
def list_transactions(
    limit: int = 50,
    db: Session = Depends(get_db),
):
    txns = (
        db.query(Transaction)
        .order_by(Transaction.txn_date.desc())
        .limit(limit)
        .all()
    )
    return txns
