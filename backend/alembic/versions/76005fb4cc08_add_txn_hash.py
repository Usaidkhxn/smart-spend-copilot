"""add txn_hash

Revision ID: 76005fb4cc08
Revises: 905801aa9527
Create Date: 2026-01-09 18:44:48.239481

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '76005fb4cc08'
down_revision: Union[str, None] = '905801aa9527'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None




def upgrade() -> None:
    op.add_column("transactions", sa.Column("txn_hash", sa.String(length=64), nullable=True))
    op.create_index("ix_transactions_txn_hash", "transactions", ["txn_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_transactions_txn_hash", table_name="transactions")
    op.drop_column("transactions", "txn_hash")

