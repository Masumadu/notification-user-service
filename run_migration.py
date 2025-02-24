import logging
import sys
from logging.config import dictConfig

from alembic import command
from alembic.config import Config
from quantum_notify_auth.exceptions import AppException
from quantum_notify_auth.log import log_config
from sqlalchemy.exc import SQLAlchemyError

from app.factory import run_seed
from config import settings


def run_alembic_migration():
    alembic_cfg = Config("./alembic.ini")
    command.upgrade(alembic_cfg, "head")


def log_error(level: int, message: object, exec_info: bool = False):
    dictConfig(log_config(settings))
    logger = logging.getLogger(__name__)
    logger.log(level, message, exc_info=exec_info)
    sys.exit(1)


try:
    run_alembic_migration()
    run_seed()
except SQLAlchemyError:
    log_error(level=50, message=None, exec_info=True)
except AppException.ValidationException as exc:
    log_error(level=50, message=exc)
