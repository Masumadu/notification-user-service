import os
from typing import List, Union

import jinja2
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader

from app.core.exceptions import AppException
from app.core.notifications import NotificationHandler
from app.models import AccountRoleModel
from app.producer import publish_to_kafka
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
            loader=FileSystemLoader(self.__template_directory())
        )

    def send(self) -> None:
        """
        Send SMS notification.
        """
        data = {
            "service_id": settings.app_id,
            "user_id": str(AccountRoleModel.super_admin_account().id),
            "recipients": self.recipients,
            "sender": "masumadu",
            "message": self.message(),
        }
        publish_to_kafka(topic="SMS_NOTIFICATION", value=data)
        return None

    def message(self):
        try:
            template = self.jinja2_environment.get_template(self.template)
            return template.render(**self.metadata)
        except jinja2.exceptions.TemplateNotFound:
            raise AppException.OperationError(
                error_message=f"template {self.template} not found"
            )

    # noinspection PyMethodMayBeStatic
    def __template_directory(self):
        # reminder: create the template directory if it doesn't exist
        template_path = f"{settings.upload_directory}/templates/sms"
        if not os.path.exists(template_path):
            os.makedirs(template_path)
        return template_path
