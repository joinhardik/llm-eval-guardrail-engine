from abc import ABC
from typing import Final, Any, Optional
from datetime import datetime, timezone


class Evaluate_Exception(Exception, ABC):
    """Base exception for the LLM evaluation """
    __slots__ = ("error_code", "timestamp", "details")

    def __init__(self, error_code : str,
    message : str, details : Optional[Any] = None):
        super().__init__(message)
        self.error_code : Final[str] = error_code
        self.timestamp : Final[datetime] = datetime.now(timezone.utc)
        self.details : Final[Optional[Any]] = details


class LLMRegressionException(Evaluate_Exception):
    """ Raised when evaluation scores fall below historical benchmark """
    __slots__ = ()


class FormatValidationException(Evaluate_Exception):
    """ Raised when evaluation scores falls below historical baseline """
    __slots__ = ()    