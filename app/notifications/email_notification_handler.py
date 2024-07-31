from typing import List, Union

import jinja2.exceptions
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader

from app.core.exceptions import AppException
from app.core.notifications import NotificationHandler
from app.models import UserAccountModel
from app.producer import publish_to_kafka
from app.utils import create_directory
from config import settings


class EmailNotificationHandler(NotificationHandler):
    def __init__(
        self,
        recipients: Union[str, List[str]],
        template_name: Union[str, None],
        metadata: Union[dict, None],
        plain_text: str = None,
    ):
        self.recipients: list = recipients
        self.template = template_name
        self.plain_text = plain_text
        self.metadata = metadata if metadata else {}
        self.jinja2_environment = Jinja2Environment(
            loader=FileSystemLoader(
                searchpath=create_directory(
                    path=settings.upload_directory, dir_name="templates/email"
                )
            )
        )

    def send(self) -> None:
        """
        Send the email notification.
        """
        data = {
            "user_id": str(UserAccountModel.get_default_super_admin_account().id),
            "sender": settings.default_mail_sender_address,
            "subject": self.metadata.get("subject"),
            "recipients": self._recipients(),
            "html_body": self.html_text(),
            "text_body": self.plain_text,
        }
        publish_to_kafka(topic=settings.kafka_email_topic, value=data)
        return None

    def html_text(self):
        try:
            template = self.jinja2_environment.get_template(self.template)
            return template.render(**self.metadata)
        except jinja2.exceptions.TemplateNotFound:
            raise AppException.InternalServerException(
                error_message=f"template {self.template} not found"
            )

    def _recipients(self):
        if not isinstance(self.recipients, list):
            return [self.recipients]
        return self.recipients
