import unittest
from dataclasses import dataclass

from veristruct import ValidationError, validate, validate_dataclass


class VeriStructRules(unittest.TestCase):
    def test_is_type_rule(self):
        self.assertEqual(validate({"count": 3}, {"count": int})["count"], 3)

    def test_range_rule(self):
        with self.assertRaises(ValidationError):
            validate({"age": -1}, {"age": {"type": int, "min": 0}})

    def test_regex_rule(self):
        validate({"code": "AB-123"}, {"code": {"type": str, "regex": r"AB-\d{3}"}})
        with self.assertRaises(ValidationError):
            validate({"code": "bad"}, {"code": {"regex": r"AB-\d{3}"}})

    def test_length_rule(self):
        with self.assertRaises(ValidationError):
            validate({"name": "x"}, {"name": {"min_length": 2}})

    def test_enum_values_rule(self):
        validate({"mode": "fast"}, {"mode": {"enum": ["fast", "safe"]}})
        with self.assertRaises(ValidationError):
            validate({"mode": "unsafe"}, {"mode": {"enum": ["fast", "safe"]}})

    def test_list_of_rule(self):
        validate({"values": [1, 2]}, {"values": {"items": int}})
        with self.assertRaises(ValidationError):
            validate({"values": [1, "x"]}, {"values": {"items": int}})

    def test_dict_of_rule(self):
        validate({"profile": {"name": "Ada"}}, {"profile": {"keys": {"name": str}}})

    def test_custom_rule(self):
        validate({"even": 4}, {"even": lambda value: value % 2 == 0})
        with self.assertRaises(ValidationError):
            validate({"even": 3}, {"even": lambda value: value % 2 == 0})


class VeriStructValidator(unittest.TestCase):
    def test_valid_dict(self):
        data = {"name": "Ada", "age": 37}
        self.assertIs(validate(data, {"name": str, "age": {"type": int, "min": 0}}), data)

    def test_invalid_dict(self):
        with self.assertRaises(ValidationError):
            validate([], {})

    def test_missing_required_field(self):
        with self.assertRaises(ValidationError):
            validate({}, {"token": {"type": str, "required": True}})

    def test_strict_mode(self):
        with self.assertRaises(ValidationError):
            validate({"known": 1, "extra": 2}, {"known": {"type": int}, "__all__": {"strict": True, "keys": {"known": int}}})

    def test_invalid_data_type(self):
        with self.assertRaises(ValidationError):
            validate({"age": "old"}, {"age": int})

    def test_dataclass_validation(self):
        @dataclass
        class User:
            name: str
        user = User("Ada")
        self.assertIs(validate_dataclass(user, {"name": {"min_length": 2}}), user)


if __name__ == "__main__":
    unittest.main()
