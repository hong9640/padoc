import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context
# 1. 프로젝트의 루트 경로를 sys.path에 추가 (이전과 동일)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# 2. app.db에서 engine을 임포트합니다.
print("DEBUG: Importing app.db.engine...")
from app.db import engine 
print("DEBUG: app.db.engine imported.")

# 3. padoc_common.models 패키지를 임포트합니다. 이것이 모든 모델을 로드하여 SQLModel.metadata를 채웁니다.
print("DEBUG: Importing padoc_common.models...")
import padoc_common.models 
print("DEBUG: padoc_common.models imported.")

from sqlmodel import SQLModel # SQLModel.metadata를 사용하기 위해 임포트
print("DEBUG: SQLModel imported.")

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = SQLModel.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
