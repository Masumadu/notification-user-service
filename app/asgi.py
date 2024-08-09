import os

from app import constants, create_app

assert (
    os.getenv("FASTAPI_CONFIG") != constants.TESTING_ENVIRONMENT
), "set FASTAPI_CONFIG=development|uat|production"

app = create_app()
