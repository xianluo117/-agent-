"""First read projection only; no legacy facts imported or writers switched.

Future projector must preserve frozen membership generations. No grants are
created: provisioning of isolated reader/projector/migrator roles is separate.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_read_projection'
down_revision = None
branch_labels = None
depends_on = None
S = 'selection_read'


def identity():
    return [sa.Column('org_id', sa.Text, primary_key=True),
            sa.Column('shop_id', sa.Text, primary_key=True)]


def upgrade():
    op.execute('CREATE SCHEMA selection_read')
    op.create_table('products', *identity(),
        sa.Column('id', sa.Text, primary_key=True),
        sa.Column('title', sa.Text, nullable=False),
        sa.Column('category', sa.Text, nullable=False),
        sa.Column('status', sa.Text, nullable=False),
        sa.Column('generation', sa.Integer, nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('generation >= 1', name='products_generation_positive'), schema=S)
    op.create_table('generations', *identity(),
        sa.Column('product_id', sa.Text, primary_key=True),
        sa.Column('generation', sa.Integer, primary_key=True),
        sa.ForeignKeyConstraint(['org_id', 'shop_id', 'product_id'],
            [f'{S}.products.{x}' for x in ('org_id', 'shop_id', 'id')]),
        sa.CheckConstraint('generation >= 1', name='generations_positive'), schema=S)
    op.create_table('batches', *identity(), sa.Column('id', sa.Text, primary_key=True), schema=S)
    op.create_table('batch_memberships', *identity(),
        sa.Column('batch_id', sa.Text, primary_key=True),
        sa.Column('product_id', sa.Text, primary_key=True),
        sa.Column('generation', sa.Integer, nullable=False),
        sa.ForeignKeyConstraint(['org_id', 'shop_id', 'batch_id'],
            [f'{S}.batches.{x}' for x in ('org_id', 'shop_id', 'id')]),
        sa.ForeignKeyConstraint(['org_id', 'shop_id', 'product_id', 'generation'],
            [f'{S}.generations.{x}' for x in ('org_id', 'shop_id', 'product_id', 'generation')]), schema=S)
    op.create_table('generation_tasks', *identity(),
        sa.Column('product_id', sa.Text, primary_key=True),
        sa.Column('generation', sa.Integer, primary_key=True),
        sa.Column('task_id', sa.Text, primary_key=True),
        sa.Column('stage', sa.Text, nullable=False),
        sa.Column('state', sa.Text, nullable=False),
        sa.ForeignKeyConstraint(['org_id', 'shop_id', 'product_id', 'generation'],
            [f'{S}.generations.{x}' for x in ('org_id', 'shop_id', 'product_id', 'generation')]), schema=S)
    op.create_index('ix_products_updated', 'products', ['updated_at', 'id'], schema=S)
    op.create_index('ix_memberships_product', 'batch_memberships',
                    ['org_id', 'shop_id', 'product_id', 'batch_id'], schema=S)


def downgrade():
    # Explicit destructive downgrade only; never CASCADE into unrelated objects.
    for table in ('generation_tasks', 'batch_memberships', 'batches', 'generations', 'products'):
        op.drop_table(table, schema=S)
    op.execute('DROP SCHEMA selection_read')
