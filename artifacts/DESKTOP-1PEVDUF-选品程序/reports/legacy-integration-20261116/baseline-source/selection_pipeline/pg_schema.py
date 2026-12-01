"""Read projection v1, NOT a migration of the 26 legacy business stores.

Only an explicitly authorized future projector may populate these tables. Import
builds metadata only; applications must never call create_all on this metadata.
"""
import sqlalchemy as sa

SCHEMA = 'selection_read'
metadata = sa.MetaData(schema=SCHEMA)


def identity():
    return [sa.Column('org_id', sa.Text, primary_key=True),
            sa.Column('shop_id', sa.Text, primary_key=True)]


products = sa.Table('products', metadata, *identity(),
    sa.Column('id', sa.Text, primary_key=True),
    sa.Column('title', sa.Text, nullable=False),
    sa.Column('category', sa.Text, nullable=False),
    sa.Column('status', sa.Text, nullable=False),
    sa.Column('generation', sa.Integer, nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint('generation >= 1', name='products_generation_positive'))

generations = sa.Table('generations', metadata, *identity(),
    sa.Column('product_id', sa.Text, primary_key=True),
    sa.Column('generation', sa.Integer, primary_key=True),
    sa.ForeignKeyConstraint(['org_id', 'shop_id', 'product_id'],
                            [f'{SCHEMA}.products.{x}' for x in ('org_id', 'shop_id', 'id')]),
    sa.CheckConstraint('generation >= 1', name='generations_positive'))

batches = sa.Table('batches', metadata, *identity(),
    sa.Column('id', sa.Text, primary_key=True))

memberships = sa.Table('batch_memberships', metadata, *identity(),
    sa.Column('batch_id', sa.Text, primary_key=True),
    sa.Column('product_id', sa.Text, primary_key=True),
    sa.Column('generation', sa.Integer, nullable=False),
    sa.ForeignKeyConstraint(['org_id', 'shop_id', 'batch_id'],
                            [f'{SCHEMA}.batches.{x}' for x in ('org_id', 'shop_id', 'id')]),
    sa.ForeignKeyConstraint(['org_id', 'shop_id', 'product_id', 'generation'],
                            [f'{SCHEMA}.generations.{x}' for x in ('org_id', 'shop_id', 'product_id', 'generation')]))

tasks = sa.Table('generation_tasks', metadata, *identity(),
    sa.Column('product_id', sa.Text, primary_key=True),
    sa.Column('generation', sa.Integer, primary_key=True),
    sa.Column('task_id', sa.Text, primary_key=True),
    sa.Column('stage', sa.Text, nullable=False),
    sa.Column('state', sa.Text, nullable=False),
    sa.ForeignKeyConstraint(['org_id', 'shop_id', 'product_id', 'generation'],
                            [f'{SCHEMA}.generations.{x}' for x in ('org_id', 'shop_id', 'product_id', 'generation')]))

sa.Index('ix_products_updated', products.c.updated_at, products.c.id)
sa.Index('ix_memberships_product', memberships.c.org_id, memberships.c.shop_id,
         memberships.c.product_id, memberships.c.batch_id)
