"""VeriStruct: declarative structural validation for Python data."""

from .validator import ValidationError, validate, validate_dataclass

__all__ = ["ValidationError", "validate", "validate_dataclass"]
__version__ = "0.1.0"
