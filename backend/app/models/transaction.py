from sqlalchemy import Float, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    __table_args__ = (
        UniqueConstraint("txn_hash", name="uq_transactions_txn_hash"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # normalized fields
    txn_date: Mapped[str] = mapped_column(String(10), index=True)  # YYYY-MM-DD
    description: Mapped[str] = mapped_column(Text)
    amount: Mapped[float] = mapped_column(Float, index=True)

    # dedupe
    txn_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    # enrichment (filled later)
    merchant: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    # source metadata
    source: Mapped[str] = mapped_column(String(50), default="upload", index=True)
