from typing import List, Union

import jinja2.exceptions
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader

from app.core.exceptions import AppException
from app.core.notifications import NotificationHandler
from app.utils import create_directory, http_request_with_exc_handler
from config import settings


class EmailNotificationHandler(NotificationHandler):
    def __init__(
        self,
        recipients: Union[str, List[str]],
        template_name: Union[str, None],
        metadata: Union[dict, None],
        plain_text: str = None,
        type_: str = None,
    ):
        self.recipients: list = recipients
        self.type_ = type_ or "generic"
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
        try:
            http_request_with_exc_handler(
                url=f"{settings.notification_base_url}/email/gateway/api/v1/send",
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "X-API-KEY": settings.notification_api_key,
                },
                json={
                    "sender": settings.default_mail_sender_address,
                    "type": self.type_,
                    "subject": self.metadata.get("subject"),
                    "recipients": self._recipients(),
                    "html_body": self.html_text(),
                    "text_body": self.plain_text,
                },
                verify=settings.notification_ssl,
            )
        except AppException.InternalServerException:
            return None

    def html_text(self):
        try:
            template = self.jinja2_environment.get_template(self.template)
            return template.render(**self.metadata)
        except jinja2.exceptions.TemplateNotFound:
            raise AppException.InternalServerException(
                error_message=f"Template({self.template}) Not Found"
            )

    def _recipients(self):
        if not isinstance(self.recipients, list):
            return [self.recipients]
        return self.recipients
