import os

from app import create_app

assert os.getenv("FASTAPI_CONFIG") != "testing", "invalid application environment"

app = create_app()
