"""Explicit instance-isolated backup receipts; no grants or data import."""
from alembic import op
import sqlalchemy as sa

revision = '0004_backup_receipts'
down_revision = '0003_delivery_receipts'
branch_labels = None
depends_on = None
S = 'selection_backups'


def upgrade():
    op.execute('CREATE SCHEMA selection_backups')
    op.create_table('backup_receipts',
        sa.Column('instance_scope', sa.Text, primary_key=True),
        sa.Column('source', sa.Text, primary_key=True),
        sa.Column('name', sa.Text, nullable=False),
        sa.Column('status', sa.Text, nullable=False),
        sa.Column('receipt', sa.Text),
        sa.Column('error', sa.Text),
        sa.Column('updated_at', sa.Text, nullable=False),
        schema=S)


def downgrade():
    op.drop_table('backup_receipts', schema=S)
    op.execute('DROP SCHEMA selection_backups')
