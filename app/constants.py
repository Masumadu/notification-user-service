import enum

# Running Environment
TESTING_ENVIRONMENT = "testing"
PRODUCTION_ENVIRONMENT = "production"
UAT_ENVIRONMENT = "uat"
DEVELOPMENT_ENVIRONMENT = "development"


class RegularExpression(enum.Enum):
    phone_number = r"(((02)[034567]|(05)[0345679])\d{7}$)|((\+233)((2)[034567]|(5)[0345679])\d{7}$)"  # noqa
    password = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"


class SortOrderEnum(enum.Enum):
    asc = "asc"
    desc = "desc"
