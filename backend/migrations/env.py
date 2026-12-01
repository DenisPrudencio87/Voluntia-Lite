import os
from alembic import context
from sqlalchemy import create_engine
from app.config import settings

url = os.getenv('MIGRATION_DATABASE_URL') or settings.database_url
if context.is_offline_mode():
    context.configure(url=url, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    with create_engine(url).connect() as conn:
        context.configure(connection=conn)
        with context.begin_transaction():
            context.run_migrations()
