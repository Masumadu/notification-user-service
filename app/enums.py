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


class AccountTypeEnum(enum.Enum):
    """
    Enumeration representing the type of an account.

    :ivar individual: Individual account type.
    :vartype individual: str
    :ivar business: Business account type.
    :vartype business: str
    """

    individual = "inactive"
    business = "active"
