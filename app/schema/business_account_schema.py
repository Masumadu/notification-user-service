import uuid
from datetime import datetime
from typing import List, Optional, Union

from pydantic import BaseModel, EmailStr
from pydantic.functional_validators import BeforeValidator
from quantum_notify_auth.utils import validate_format_phone, validate_password
from typing_extensions import Annotated


class BusinessContactPersonSchema(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Annotated[str, BeforeValidator(validate_format_phone)]
    title: str


class BusinessRegistrationSchema(BaseModel):
    legal_name: str
    trade_name: str
    office_address: str
    postal_address: str
    head_office_address: Union[str, None]
    telephone_numbers: List[Annotated[str, BeforeValidator(validate_format_phone)]]
    country_of_head_office: str
    email_addresses: List[EmailStr]
    director_names: List[str]
    contact_person: BusinessContactPersonSchema
    business_nature: str
    regulatory_bodies: List[str]

    class Config:
        from_attributes = True


class BusinessUpdateSchema(BaseModel):
    trade_name: Optional[str] = None
    office_address: Optional[str] = None
    head_office_address: Optional[str] = None
    director_names: List[str] = None
    contact_person: BusinessContactPersonSchema = None


class BusinessUserDataSchema(BaseModel):
    id: uuid.UUID
    email: EmailStr
    phone: str

    class Config:
        from_attributes = True


class BusinessUserSchema(BaseModel):
    id: uuid.UUID
    data: BusinessUserDataSchema
    business_id: uuid.UUID
    created_at: datetime
    updated_by: Optional[uuid.UUID]
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        from_attributes = True


class BusinessAdminAccountSchema(BaseModel):
    email: EmailStr
    phone: Annotated[str, BeforeValidator(validate_format_phone)]
    password: Annotated[str, BeforeValidator(validate_password)]


class BusinessUserAccountSchema(BaseModel):
    email: EmailStr
    phone: Annotated[str, BeforeValidator(validate_format_phone)]
    password: Annotated[str, BeforeValidator(validate_password)]


class BusinessRegistrationApprovalSchema(BaseModel):
    business_id: uuid.UUID
    approve: bool


class BusinessUserLoginSchema(BaseModel):
    email: EmailStr
    password: Annotated[str, BeforeValidator(validate_password)]


class BusinessUserResetTemporalPasswordSchema(BaseModel):
    email: EmailStr
    temporal_password: str
    new_password: Annotated[str, BeforeValidator(validate_password)]


class BusinessSchema(BusinessRegistrationSchema):
    id: uuid.UUID
    trade_name: Union[str, None]
    created_by: Union[uuid.UUID, None]
    created_at: datetime
    approved: bool
    approved_by: Union[uuid.UUID, None]
    approved_at: Union[datetime, None]
    rejected: bool
    rejected_by: Union[uuid.UUID, None]
    rejected_at: Union[datetime, None]
    updated_by: Union[uuid.UUID, None]
    updated_at: Union[datetime, None]


class BusinessAccountSchema(BusinessRegistrationSchema):
    id: uuid.UUID
    trade_name: Optional[str]
    created_by: Union[uuid.UUID, None]
    created_at: datetime
    approved: bool
    approved_by: Union[uuid.UUID, None]
    approved_at: Union[datetime, None]
    rejected: bool
    rejected_by: Union[uuid.UUID, None]
    rejected_at: Union[datetime, None]
    updated_by: Union[uuid.UUID, None]
    updated_at: Union[datetime, None]
