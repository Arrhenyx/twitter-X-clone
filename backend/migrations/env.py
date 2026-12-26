from alembic import context
from backend.app.database import engine
from backend.app.models import Base

config = context.config
target_metadata = Base.metadata

def run_migrations_offline():
    context.configure(url=str(engine.url), target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction(): context.run_migrations()

def run_migrations_online():
    connection = config.attributes.get("connection")
    if connection is None:
        with engine.connect() as own_connection:
            _run(own_connection)
    else:
        _run(connection)

def _run(connection):
    context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
    with context.begin_transaction(): context.run_migrations()

if context.is_offline_mode(): run_migrations_offline()
else: run_migrations_online()
