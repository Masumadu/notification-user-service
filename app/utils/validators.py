import re

from app.constants import RegularExpression
from app.core.exceptions import AppException


def validate_phone_number(phone_number: str):
    # reminder: split regex into local and international format
    split_regex = RegularExpression.phone_number.value.split("|")
    # reminder: check if phone number is in local format
    local_format = re.fullmatch("|".join(split_regex[:2]), phone_number)
    # reminder: check if phone number is in international format
    international_format = re.fullmatch("|".join(split_regex[2:]), phone_number)
    if not local_format and not international_format:
        raise AppException.ValidationException(
            error_message="invalid phone number format"
        )
    # reminder: convert local format to international format
    if local_format:
        phone_number = re.sub(r"^0", "+233", phone_number)
    return phone_number


def validate_password(password):
    # reminder: check if pin matches expected pattern
    if not re.match(RegularExpression.password.value, password):
        raise AppException.ValidationException(error_message="invalid password format")
    return password


def validate_required_field(value):
    # reminder: check if value is none or not
    if not value:
        raise AppException.ValidationException(
            error_message="None value in required field"
        )
    return value


def remove_none_fields(data: dict):
    data = {key: value for key, value in data.items() if value not in [None, ""]}
    return data
