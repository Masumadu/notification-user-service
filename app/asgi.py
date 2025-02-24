import os

from quantum_notify_auth import constants

from app import create_app

assert (
    os.getenv("APP_ENV") != constants.TESTING_ENVIRONMENT
), "set APP_ENV=development|uat|production"

app = create_app()
