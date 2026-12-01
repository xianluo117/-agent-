"""Explicit instance-isolated delivery receipts, separate from business schema.

No grants, data import, production switch, or cascading schema removal.
"""
from alembic import op
import sqlalchemy as sa

revision = '0003_delivery_receipts'
down_revision = '0002_product_numbers'
branch_labels = None
depends_on = None
S = 'selection_receipts'


def upgrade():
    op.execute('CREATE SCHEMA selection_receipts')
    op.create_table('delivery_receipts',
        sa.Column('instance_scope', sa.Text, primary_key=True),
        sa.Column('scope', sa.Text, primary_key=True),
        sa.Column('operation_id', sa.Text, primary_key=True),
        sa.Column('path', sa.Text, nullable=False),
        sa.Column('body', sa.Text, nullable=False),
        sa.Column('idempotency_key', sa.Text, nullable=False),
        sa.Column('state', sa.Text, nullable=False),
        sa.Column('response', sa.Text),
        sa.Column('error', sa.Text),
        sa.Column('evidence', sa.Text),
        schema=S)


def downgrade():
    op.drop_table('delivery_receipts', schema=S)
    op.execute('DROP SCHEMA selection_receipts')
