from fastapi import HTTPException as FastApiHTTPException
from fastapi.logger import logger


class HTTPException(FastApiHTTPException):
    def __init__(self, status_code, error_message, context=None):
        self.code = status_code
        self.error_message = error_message
        self.context = context
        logger.critical(self.context) if self.context else None
        super(HTTPException, self).__init__(
            status_code=status_code, detail=error_message
        )
