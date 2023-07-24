from typing import List, Union

from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader

from app.core.notifications import NotificationHandler
from app.producer import publish_to_kafka
from config import settings


class EmailNotificationHandler(NotificationHandler):
    def __init__(
        self,
        recipients: List[str],
        template_name: Union[str, None],
        plain_text: Union[str, None],
        metadata: Union[dict, None],
    ):
        self.recipients: list = recipients
        self.template = template_name
        self.plain_text = plain_text
        self.metadata = metadata if metadata else {}
        self.jinja2_environment = Jinja2Environment(
            loader=FileSystemLoader(f"{settings.app_root}/app/static/templates/email")
        )

    def send(self) -> None:
        """
        Send the email notification.
        """
        data = {
            "service_id": settings.app_id,
            "user_id": self.metadata.get("user_id"),
            "sender": "apps@newgas.online",
            "subject": "Account Verification Link",
            "recipients": self.recipients,
            "html_body": self.html_text(),
            "text_body": self.plain_text,
        }
        publish_to_kafka(topic="EMAIL_NOTIFICATION", value=data)
        return None

    def html_text(self):
        template = self.jinja2_environment.get_template(self.template)
        html_text = template.render(**self.metadata)
        return html_text
