# VeriStruct

**Declarative structural contracts for Python data.**

VeriStruct is a small, dependency-free validation toolkit for checking dictionaries, nested values, custom predicates, and dataclass instances.

## Features

- Primitive type checks and required fields
- Numeric ranges and string/list length limits
- Enumerations and regular-expression constraints
- Nested dictionary keys and list item validation
- Custom predicate functions
- Dataclass instance auditing
- Human-readable errors with field paths
- No third-party runtime dependencies

## Quick start

```python
from veristruct import validate

user = {"name": "Ada", "age": 37}
validate(user, {
    "name": {"type": str, "min_length": 2},
    "age": {"type": int, "min": 0, "max": 130},
})
```

## Run tests

```bash
python -m unittest discover -v
```

## License

MIT.
