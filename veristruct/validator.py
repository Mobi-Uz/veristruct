"""Small, dependency-free validation engine for Python mappings and dataclasses."""

from __future__ import annotations

import re
from dataclasses import fields, is_dataclass
from typing import Any, Callable


class ValidationError(ValueError):
    """Raised when data does not satisfy a declared VeriStruct schema."""


def _check(value: Any, rule: Any, path: str) -> None:
    if callable(rule):
        try:
            valid = bool(rule(value))
        except Exception as exc:
            raise ValidationError(f"{path}: custom validator raised {type(exc).__name__}") from exc
        if not valid:
            raise ValidationError(f"{path}: custom validation failed")
        return

    if isinstance(rule, type):
        if not isinstance(value, rule):
            raise ValidationError(f"{path}: expected {rule.__name__}, got {type(value).__name__}")
        return

    if not isinstance(rule, dict):
        raise TypeError(f"Unsupported rule for {path}: {rule!r}")

    if "type" in rule and not isinstance(value, rule["type"]):
        expected = getattr(rule["type"], "__name__", str(rule["type"]))
        raise ValidationError(f"{path}: expected {expected}, got {type(value).__name__}")

    if "required" in rule and rule["required"] and value is None:
        raise ValidationError(f"{path}: value is required")

    if "enum" in rule and value not in rule["enum"]:
        raise ValidationError(f"{path}: value is not one of the allowed options")

    if "min_length" in rule and len(value) < rule["min_length"]:
        raise ValidationError(f"{path}: length is below {rule['min_length']}")
    if "max_length" in rule and len(value) > rule["max_length"]:
        raise ValidationError(f"{path}: length exceeds {rule['max_length']}")

    if "min" in rule and value < rule["min"]:
        raise ValidationError(f"{path}: value is below {rule['min']}")
    if "max" in rule and value > rule["max"]:
        raise ValidationError(f"{path}: value is above {rule['max']}")

    if "regex" in rule:
        if not isinstance(value, str) or re.fullmatch(rule["regex"], value) is None:
            raise ValidationError(f"{path}: value does not match the required pattern")

    if "items" in rule:
        if not isinstance(value, list):
            raise ValidationError(f"{path}: expected list")
        for index, item in enumerate(value):
            _check(item, rule["items"], f"{path}[{index}]")

    if "keys" in rule:
        if not isinstance(value, dict):
            raise ValidationError(f"{path}: expected dict")
        for key, subrule in rule["keys"].items():
            if key not in value:
                raise ValidationError(f"{path}.{key}: missing required key")
            _check(value[key], subrule, f"{path}.{key}")

    if "strict" in rule and rule["strict"] and "keys" in rule:
        extra = set(value) - set(rule["keys"])
        if extra:
            raise ValidationError(f"{path}: unexpected keys: {', '.join(map(str, sorted(extra)))}")


def validate(data: Any, schema: dict[str, Any]) -> Any:
    """Validate a mapping using field rules and return the original data.

    Schema examples:
        {"age": {"type": int, "min": 0}, "email": {"type": str, "regex": r".+@.+"}}
    """
    if not isinstance(data, dict):
        raise ValidationError("data: expected dict")
    if not isinstance(schema, dict):
        raise TypeError("schema must be a dict")
    for key, rule in schema.items():
        if key not in data:
            if isinstance(rule, dict) and rule.get("required", False):
                raise ValidationError(f"{key}: missing required field")
            continue
        _check(data[key], rule, str(key))
    return data


def validate_dataclass(instance: Any, schema: dict[str, Any] | None = None) -> Any:
    """Validate a dataclass instance, optionally with additional field rules."""
    if not is_dataclass(instance) or isinstance(instance, type):
        raise TypeError("instance must be a dataclass instance")
    declared = {field.name: field.type for field in fields(instance)}
    values = {field.name: getattr(instance, field.name) for field in fields(instance)}
    for name, expected in declared.items():
        if name in values and isinstance(expected, type) and not isinstance(values[name], expected):
            raise ValidationError(f"{name}: expected {expected.__name__}, got {type(values[name]).__name__}")
    if schema:
        validate(values, schema)
    return instance
