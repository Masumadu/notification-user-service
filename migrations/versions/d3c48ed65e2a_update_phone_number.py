"""update phone number

Revision ID: d3c48ed65e2a
Revises: 62c62c505185
Create Date: 2025-05-19 11:48:07.425611

"""
from alembic import op

# revision identifiers, used by Alembic.
revision = "d3c48ed65e2a"
down_revision = "62c62c505185"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "UPDATE user_accounts SET phone = REPLACE(phone, '+', '') WHERE phone LIKE '+%';"
    )


def downgrade() -> None:
    op.execute(
        "UPDATE user_accounts SET phone = '+' || phone WHERE phone NOT LIKE '+%' AND phone ~ '^[0-9]+$';"
    )
