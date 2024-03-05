import uuid
from datetime import date, datetime
from typing import Optional, Union

from pydantic import BaseModel, EmailStr
from pydantic.functional_validators import BeforeValidator
from typing_extensions import Annotated

from app.enums import AccountStatusEnum, AccountTypeEnum
from app.utils import validate_password, validate_phone_number

from .role_schema import AccountRoleSchema


class IndividualSchema(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: Union[date, None]
    address: Union[dict, None]

    class Config:
        from_attributes = True


class IndividualRegistrationSchema(BaseModel):
    phone: Annotated[str, BeforeValidator(validate_phone_number)]
    email: EmailStr
    password: Annotated[str, BeforeValidator(validate_password)]
    first_name: str
    last_name: str


class IndividualProfileUpdateSchema(BaseModel):
    first_name: str = None
    last_name: str = None
    date_of_birth: date = None
    address: dict = None


class IndividualLoginSchema(BaseModel):
    phone: Annotated[str, BeforeValidator(validate_phone_number)]
    password: Annotated[str, BeforeValidator(validate_password)]


class IndividualPasswordResetRequestSchema(BaseModel):
    phone: Annotated[str, BeforeValidator(validate_phone_number)]
