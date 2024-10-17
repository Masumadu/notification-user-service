import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from app import constants


class BaseConfig(BaseSettings):
    # reminder: general application settings
    app_id: str = "Quantum-Notification-User-Service"
    fastapi_config: str = ""
    log_header: str = f"{app_id}-Log"
    secret_key: str = ""
    cors_origins: str = "*"
    app_root: str = str(Path(__file__).parent)
    upload_directory: str = f"{app_root}/app/static"
    host_uri: str = ""
    super_admin_username: str = ""
    super_admin_email: str = ""
    super_admin_password: str = ""
    super_admin_phone: str = ""
    default_sms_sender: str = ""
    maintainer_mail_address: str = ""
    master_otp_code: str = ""
    # reminder: postgres database config
    db_host: str = ""
    db_user: str = ""
    db_password: str = ""
    db_name: str = ""
    db_port: str = ""
    db_ssl: bool = True
    # reminder: redis server config
    redis_server: str = ""
    redis_port: str = ""
    redis_password: str = ""
    # reminder: jwt config
    jwt_algorithms: list = ["HS256", "RS256"]
    jwt_public_key: str = ""
    # reminder: mail server config
    mail_server: str = ""
    mail_server_port: str = ""
    default_mail_sender_address: str = ""
    default_mail_sender: str = ""
    default_mail_sender_password: str = ""
    # KEYCLOAK CONFIGURATION
    keycloak_client_id: str = ""
    keycloak_client_secret: str = ""
    keycloak_uri: str = ""
    keycloak_realm: str = ""
    keycloak_realm_admin_username: str = ""
    keycloak_realm_admin_password: str = ""
    # KAFKA CONFIGURATION
    kafka_bootstrap_servers: str = ""
    kafka_server_username: str = ""
    kafka_server_password: str = ""
    kafka_sms_topic: str = ""
    kafka_email_topic: str = ""
    # OBJECT STORAGE CONFIGURATION(CEPH)
    object_storage_url: str = ""
    object_storage_access_key: str = ""
    object_storage_secret_key: str = ""
    object_storage_bucket: str = ""
    # QUANTUM NOTIFICATION SERVER
    quantum_notification_server_url: str = ""
    quantum_notification_api_key: str = ""
    quantum_notification_email_sender: str = ""
    quantum_notification_sms_sender: str = ""
    quantum_notification_ssl: bool = True

    @property
    def SQLALCHEMY_DATABASE_URI(self):  # noqa
        return "postgresql+psycopg2://{db_user}:{password}@{host}:{port}/{db_name}".format(  # noqa
            db_user=self.db_user,
            host=self.db_host,
            password=self.db_password,
            port=self.db_port,
            db_name=self.db_name,
        )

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
    test_db_host: str = ""
    test_db_user: str = ""
    test_db_password: str = ""
    test_db_name: str = ""
    test_db_port: str = ""
    object_storage_url: str = "http://localhost"
    host_uri: str = "http://localhost"
    db_ssl: bool = False

    @property
    def SQLALCHEMY_DATABASE_URI(self):  # noqa
        return "postgresql+psycopg2://{db_user}:{password}@{host}:{port}/{db_name}".format(  # noqa
            db_user=self.test_db_user,
            host=self.test_db_host,
            password=self.test_db_password,
            port=self.test_db_port,
            db_name=self.test_db_name,
        )


def get_settings():
    load_dotenv(".env")
    config_cls_dict = {
        constants.DEVELOPMENT_ENVIRONMENT: DevelopmentConfig,
        constants.UAT_ENVIRONMENT: UatConfig,
        constants.PRODUCTION_ENVIRONMENT: ProductionConfig,
        constants.TESTING_ENVIRONMENT: TestingConfig,
    }
    config_name = os.getenv("FASTAPI_CONFIG", default=constants.DEVELOPMENT_ENVIRONMENT)
    config_cls = config_cls_dict[config_name]
    return config_cls()


settings = get_settings()
