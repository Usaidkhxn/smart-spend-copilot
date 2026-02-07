from alembic import op
import sqlalchemy as sa


def upgrade() -> None:
    # 1) add as nullable first (because existing rows)
    op.add_column("transactions", sa.Column("txn_hash", sa.String(length=64), nullable=True))

    # 2) backfill for existing rows using SQL (md5 is built-in)
    # NOTE: md5 returns 32 chars; that's fine. We'll still keep column size 64.
    op.execute("""
        UPDATE transactions
        SET txn_hash = md5(txn_date || '|' || description || '|' || amount::text)
        WHERE txn_hash IS NULL
    """)

    # 3) now enforce NOT NULL
    op.alter_column("transactions", "txn_hash", nullable=False)

    # 4) unique index for dedupe
    op.create_index("ix_transactions_txn_hash", "transactions", ["txn_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_transactions_txn_hash", table_name="transactions")
    op.drop_column("transactions", "txn_hash")
