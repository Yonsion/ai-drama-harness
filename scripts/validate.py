#!/usr/bin/env python3
"""Minimal JSON validator against schemas/*.schema.json (required keys, simple types, enums).

  validate.py shot projects/demo/episodes/ep01/shots/001.json
  validate.py episode_plan projects/demo/plan/episode_plan.json
"""
import sys
from pathlib import Path

import common as c

REPO = Path(__file__).resolve().parent.parent
TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "array": list, "object": dict}


def check(schema, data, path, errors):
    t = schema.get("type")
    if t and not isinstance(data, TYPES[t]):
        errors.append(f"{path}: expected {t}")
        return
    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: {data!r} not in {schema['enum']}")
    if t == "object":
        for key in schema.get("required", []):
            if key not in data:
                errors.append(f"{path}.{key}: required")
        for key, sub in schema.get("properties", {}).items():
            if key in data:
                check(sub, data[key], f"{path}.{key}", errors)
    if t == "array" and "items" in schema:
        for i, item in enumerate(data):
            check(schema["items"], item, f"{path}[{i}]", errors)


def main():
    if len(sys.argv) != 3:
        c.die("usage: validate.py <schema_name> <file.json>")
    schema = c.load_json(REPO / "schemas" / f"{sys.argv[1]}.schema.json")
    data = c.load_json(sys.argv[2])
    errors = []
    check(schema, data, "$", errors)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("OK valid")


if __name__ == "__main__":
    main()
