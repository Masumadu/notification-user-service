from typing import List, Union

import jinja2
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader

from app.core.exceptions import AppException
from app.core.notifications import NotificationHandler
from app.models import UserAccountModel
from app.producer import publish_to_kafka
from app.utils import create_directory
from config import settings


class SMSNotificationHandler(NotificationHandler):
    def __init__(
        self,
        recipients: List[str],
        template_name: Union[str, None],
        metadata: Union[dict, None],
    ):
        self.recipients: list = recipients
        self.template = template_name
        self.metadata = metadata if metadata else {}
        self.jinja2_environment = Jinja2Environment(
            loader=FileSystemLoader(
                searchpath=create_directory(
                    path=settings.upload_directory, dir_name="templates/sms"
                )
            )
        )

    def send(self) -> None:
        """
        Send SMS notification.
        """
        data = {
            "service_id": settings.app_id,
            "user_id": str(UserAccountModel.get_default_super_admin_account().id),
            "recipients": self.recipients,
            "sender": settings.default_sms_sender,
            "message": self.message(),
        }
        publish_to_kafka(topic=settings.kafka_sms_topic, value=data)
        return None

    def message(self):
        try:
            template = self.jinja2_environment.get_template(self.template)
            return template.render(**self.metadata)
        except jinja2.exceptions.TemplateNotFound:
            raise AppException.InternalServerException(
                error_message=f"template {self.template} not found"
            )
