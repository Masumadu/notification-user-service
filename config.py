import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from app import constants


class BaseConfig(BaseSettings):
    # general application settings
    app_name: str = "User Service"
    app_env: str = ""
    secret_key: str = ""
    log_header: str = f"{app_name} Log"
    cors_origins: str = "*"
    app_root: str = str(Path(__file__).parent)
    upload_directory: str = f"{app_root}/app/static"
    host_uri: str = ""
    super_admin_username: str = ""
    super_admin_email: str = ""
    super_admin_password: str = ""
    super_admin_phone: str = ""
    maintainer_mail_address: str = ""
    # database configuration
    db_uri: str = ""
    db_connection_pool: bool = True
    # redis server configuration
    redis_uri: str = ""
    # mail server configuration
    mail_server: str = ""
    mail_server_port: str = ""
    default_mail_sender_address: str = ""
    default_mail_sender: str = ""
    default_mail_sender_password: str = ""
    # keycloak configuration
    keycloak_client_id: str = ""
    keycloak_client_secret: str = ""
    keycloak_uri: str = ""
    keycloak_realm: str = ""
    keycloak_realm_admin_username: str = ""
    keycloak_realm_admin_password: str = ""
    jwt_algorithms: list = ["HS256", "RS256"]
    jwt_public_key: str = ""
    # notification server configuration
    notification_base_url: str = ""
    notification_api_key: str = ""
    notification_email_sender: str = ""
    notification_sms_sender: str = ""
    notification_ssl: bool = True

    @property
    def SQLALCHEMY_DATABASE_URI(self):  # noqa
        return self.db_uri

    class Config:
        env_file = ".env"
        extra = "allow"


class DevelopmentConfig(BaseConfig):
    pass


class UatConfig(BaseConfig):
    pass


class ProductionConfig(BaseConfig):
    pass


class TestingConfig(BaseConfig):
    test_db_uri: str = ""

    @property
    def SQLALCHEMY_DATABASE_URI(self):  # noqa
        return self.test_db_uri


def get_settings():
    load_dotenv(".env")
    config_cls_dict = {
        constants.DEVELOPMENT_ENVIRONMENT: DevelopmentConfig,
        constants.UAT_ENVIRONMENT: UatConfig,
        constants.PRODUCTION_ENVIRONMENT: ProductionConfig,
        constants.TESTING_ENVIRONMENT: TestingConfig,
    }
    config_name = os.getenv("APP_ENV", default=constants.DEVELOPMENT_ENVIRONMENT)
    config_cls = config_cls_dict[config_name]
    return config_cls()


settings = get_settings()
