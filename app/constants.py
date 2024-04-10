# Application Settings
APPLICATION_ID = "Quantum Notification User Service"
LOG_HEADER = f"{APPLICATION_ID}_log"

# Running Environment
TESTING_ENVIRONMENT = "testing"
PRODUCTION_ENVIRONMENT = "production"
UAT_ENVIRONMENT = "uat"
DEVELOPMENT_ENVIRONMENT = "development"

# Assertion Definitions
ASSERT_OBJECT_NOT_DICT = "object is not a dict"
ASSERT_OBJECT_NOT_LIST = "object is not a list"
ASSERT_OBJECT_IS_NULL = "object cannot be null"

# Exception Messages
EXC_NOT_FOUND = "{} not found"
EXC_FOUND = "{} exists"
EXC_INVALID_INPUT = "invalid {}"
EXC_EXPIRED_INPUT = "{} has expired"


# factory settings
MASTER_OTP_CODE = ["123456"]
USER_OTP_CODE = "{user_id}_otp_code"
USER_SEC_CODE = "{user_id}_sec_code"
