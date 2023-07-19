import logging
from logging.config import dictConfig

from alembic import command
from alembic.config import Config
from sqlalchemy.exc import SQLAlchemyError

from app.core.log import log_config
from app.factory import run_seed


def run_alembic_migration():
    alembic_cfg = Config("./alembic.ini")
    command.upgrade(alembic_cfg, "head")


try:
    run_alembic_migration()
    run_seed()
except SQLAlchemyError:
    # configure logging
    dictConfig(log_config())
    logger = logging.getLogger(__name__)
    logger.critical("", exc_info=True)
