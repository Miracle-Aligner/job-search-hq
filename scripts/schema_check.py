"""A minimal, dependency-free JSON Schema validator.

This is NOT a general-purpose implementation. It supports exactly the keyword
subset used by `schema/vacancy.schema.json`, so the schema can stay the single
source of truth without pulling in a third-party validator (the project is
stdlib-only at runtime):

    type (str or list), enum, const, required, properties,
    additionalProperties (boolean), items, minimum, maximum, minItems,
    minLength, anyOf, and local "$ref" (#/… JSON pointers).

`validate(instance, schema)` returns a list of human-readable error strings
(empty == valid).
"""
from __future__ import annotations

_PY_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "null": type(None),
}


def _is_type(value: object, t: str) -> bool:
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == "boolean":
        return isinstance(value, bool)
    py = _PY_TYPES.get(t)
    return True if py is None else isinstance(value, py)


def _resolve(root: dict, ref: str) -> dict:
    if not ref.startswith("#"):
        return {}
    node: object = root
    for part in ref.lstrip("#").split("/"):
        if not part:
            continue
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict):
            node = node.get(part, {})
        else:
            return {}
    return node if isinstance(node, dict) else {}


def validate(instance: object, schema: dict, root: dict | None = None,
             path: str = "$", errors: list | None = None) -> list:
    if errors is None:
        errors = []
    if root is None:
        root = schema
    if "$ref" in schema:
        schema = _resolve(root, schema["$ref"])

    if "type" in schema:
        types = schema["type"]
        if isinstance(types, str):
            types = [types]
        if not any(_is_type(instance, t) for t in types):
            errors.append(f"{path}: expected type {schema['type']}, got {type(instance).__name__}")
            return errors  # downstream checks would be noise

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not one of {schema['enum']}")
    if "anyOf" in schema and not any(
        not validate(instance, sub, root, path, []) for sub in schema["anyOf"]
    ):
        errors.append(f"{path}: matches none of the allowed shapes")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
    if isinstance(instance, str) and "minLength" in schema and len(instance) < schema["minLength"]:
        errors.append(f"{path}: shorter than minLength {schema['minLength']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "items" in schema:
            for i, item in enumerate(instance):
                validate(item, schema["items"], root, f"{path}[{i}]", errors)

    if isinstance(instance, dict):
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}: missing required property '{req}'")
        props = schema.get("properties", {})
        additional = schema.get("additionalProperties", True)
        for key, val in instance.items():
            if key in props:
                validate(val, props[key], root, f"{path}.{key}", errors)
            elif additional is False:
                errors.append(f"{path}: unexpected property '{key}'")

    return errors
