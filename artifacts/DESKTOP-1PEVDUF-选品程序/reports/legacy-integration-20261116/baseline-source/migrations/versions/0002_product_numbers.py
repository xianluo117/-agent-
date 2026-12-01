"""First business persistence slice: scoped frozen product numbers only.

No automatic import, writer switch, or grants. Callers explicitly authorize
snapshot transfer separately. Downgrade destroys this slice only, never CASCADE.
"""
from alembic import op
import sqlalchemy as sa

revision = '0002_product_numbers'
down_revision = '0001_read_projection'
branch_labels = None
depends_on = None
S = 'selection_business'


def upgrade():
    op.execute('CREATE SCHEMA selection_business')
    op.create_table('product_numbers',
        sa.Column('scope', sa.Text, primary_key=True),
        sa.Column('source_key', sa.Text, primary_key=True),
        sa.Column('old_spu', sa.Text, nullable=False),
        sa.Column('category_leaf', sa.Text, nullable=False),
        sa.Column('category_prefix', sa.Text, nullable=False),
        sa.Column('max_purchase_price', sa.Text, nullable=False),
        sa.Column('number', sa.Text, nullable=False),
        sa.Column('assigned_at', sa.Text, nullable=False),
        sa.Column('export_date', sa.Text, nullable=False),
        sa.UniqueConstraint('scope', 'number', name='uq_product_numbers_scope_number'),
        schema=S)


def downgrade():
    op.drop_table('product_numbers', schema=S)
    op.execute('DROP SCHEMA selection_business')
