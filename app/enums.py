import enum


class AccountStatusEnum(enum.Enum):
    """
    Enumeration representing the status of an account.

    :ivar inactive: Inactive account status.
    :vartype inactive: str
    :ivar active: Active account status.
    :vartype active: str
    :ivar disabled: Disabled account status.
    :vartype disabled: str
    :ivar blocked: Blocked account status.
    :vartype blocked: str
    """

    inactive = "inactive"
    active = "active"
    disabled = "disabled"
    blocked = "blocked"
    deactivated = "deactivated"


class AccountTypeEnum(enum.Enum):
    """
    Enumeration representing the type of an account.

    :ivar individual: Individual account type.
    :vartype individual: str
    :ivar business: Business account type.
    :vartype business: str
    """

    individual = "individual"
    business = "business"
    admin = "admin"


class SmsStatusEnum(enum.Enum):
    """
    Enumeration representing the status of sms.

    :ivar sent_to_provider: sent_to_provider sms status.
    :vartype sent_to_provider: str
    :ivar sent_to_user: sent_to_user sms status.
    :vartype sent_to_user : str
    :ivar not_sent_to_provider : not_sent_to_provider sms status.
    :vartype not_sent_to_provider: str
    :ivar not_sent_to_user: not_sent_to_user sms status.
    :vartype not_sent_to_user: str
    """

    sent_to_provider = "sent_to_provider"
    sent_to_user = "sent_to_user"
    not_sent_to_provider = "not_sent_to_provider"
    not_sent_to_user = "not_sent_to_user"


class SenderIdStatusEnum(enum.Enum):
    """
    Enum representing the status of a sender ID.

    Attributes:
        pending (str): The sender ID is pending approval.
        approved (str): The sender ID has been approved.
        rejected (str): The sender ID has been rejected.
    """

    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class RegularExpression(enum.Enum):
    phone_number = r"(((02)[03467]|(05)[0345679])\d{7}$)|((\+233)((2)[03467]|(5)[0345679])\d{7}$)"  # noqa
    password = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"


class AccountRoleEnum(enum.Enum):
    super_admin = "super_admin"
    admin = "admin"
    user = "user"


class ServiceTypeEnum(enum.Enum):
    sms = "sms"
    email = "email"
    push = "push"
    whatsapp = "whatsapp"


class PlanTypeEnum(enum.Enum):
    daily = "daily"
    monthly = "monthly"
    yearly = "yearly"


class SortOrderEnum(enum.Enum):
    asc = "asc"
    desc = "desc"
