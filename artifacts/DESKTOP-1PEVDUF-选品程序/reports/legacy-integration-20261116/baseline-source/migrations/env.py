"""Explicit invocation only. No env files, URL fallback or implicit connections."""
from alembic import context
import sqlalchemy as sa
from sqlalchemy.engine import make_url

config = context.config
url = config.attributes.get('url')
if url is None or make_url(url).drivername != 'postgresql+psycopg':
    raise ValueError('explicit PostgreSQL psycopg3 Config.attributes[url] required')

if context.is_offline_mode():
    context.configure(url=url, literal_binds=True, dialect_opts={'paramstyle': 'named'})
    with context.begin_transaction():
        context.run_migrations()
else:
    if config.attributes.get('allow_online') is not True:
        raise ValueError('online migrations require explicit allow_online authorization')
    engine = sa.create_engine(url, poolclass=sa.pool.NullPool, hide_parameters=True,
                              connect_args={'connect_timeout': 5})
    try:
        with engine.connect() as connection:
            context.configure(connection=connection)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
