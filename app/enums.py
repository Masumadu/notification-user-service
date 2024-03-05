import enum


class AccountStatusEnum(enum.Enum):
    inactive = "inactive"
    active = "active"
    disabled = "disabled"
    blocked = "blocked"
    deactivated = "deactivated"


class AccountTypeEnum(enum.Enum):
    individual = "individual"
    business = "business"
    admin = "admin"


class SmsStatusEnum(enum.Enum):
    sent_to_provider = "sent_to_provider"
    sent_to_user = "sent_to_user"
    not_sent_to_provider = "not_sent_to_provider"
    not_sent_to_user = "not_sent_to_user"


class SenderIdStatusEnum(enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class RegularExpression(enum.Enum):
    phone_number = r"(((02)[034267]|(05)[0345679])\d{7}$)|((\+233)((2)[034267]|(5)[0345679])\d{7}$)"  # noqa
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
