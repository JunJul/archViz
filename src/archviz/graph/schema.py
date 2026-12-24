"""Export the dataclasses to JSON Schema.

Run `python -m archviz.graph.schema schema` from the repository root to
regenerate the committed files, or add `--check` to only compare them.
"""

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import fields, is_dataclass
from pathlib import Path
from types import NoneType, UnionType
from typing import Any, Literal, Union, get_args, get_origin, get_type_hints

from archviz.graph.model import MODEL_GRAPH_SCHEMA_VERSION, ModelGraph

JsonObject = dict[str, Any]

# File name to root dataclass and schema version.
SCHEMAS: dict[str, tuple[type, str]] = {
    "modelgraph.schema.json": (ModelGraph, MODEL_GRAPH_SCHEMA_VERSION),
}

_SCALARS = {str: "string", int: "integer", NoneType: "null"}


def json_schema(root: type, version: str) -> JsonObject:
    """Return the JSON Schema for a dataclass and every dataclass it uses.

    Objects allow unknown fields, so a newer file stays valid for older readers.
    """
    defs: dict[str, JsonObject] = {}
    ref = _convert(root, defs)
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": root.__name__,
        "description": f"Schema version {version}",
        **ref,
        "$defs": defs,
    }


def _convert(tp: Any, defs: dict[str, JsonObject]) -> JsonObject:
    if tp in _SCALARS:
        return {"type": _SCALARS[tp]}
    origin, args = get_origin(tp), get_args(tp)
    if origin is Literal:
        return {"type": "string", "enum": list(args)}
    if origin in (Union, UnionType):
        return {"anyOf": [_convert(arg, defs) for arg in args]}
    if origin is list:
        return {"type": "array", "items": _convert(args[0], defs)}
    if origin is dict and args[0] is str:
        return {"type": "object", "additionalProperties": _convert(args[1], defs)}
    if is_dataclass(tp) and isinstance(tp, type):
        if tp.__name__ not in defs:
            definition: JsonObject = {"type": "object"}
            defs[tp.__name__] = definition  # registered first, so cycles end
            hints = get_type_hints(tp)
            names = [field.name for field in fields(tp)]
            definition["properties"] = {n: _convert(hints[n], defs) for n in names}
            definition["required"] = names
        return {"$ref": f"#/$defs/{tp.__name__}"}
    raise TypeError(f"no JSON Schema mapping for {tp!r}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m archviz.graph.schema")
    parser.add_argument("directory", type=Path, help="where the schema files live")
    parser.add_argument(
        "--check", action="store_true", help="fail if a file is stale; write nothing"
    )
    args = parser.parse_args(argv)
    stale = False
    for name, (root, version) in SCHEMAS.items():
        path: Path = args.directory / name
        text = json.dumps(json_schema(root, version), indent=2, sort_keys=True) + "\n"
        if not args.check:
            path.write_text(text, encoding="utf-8", newline="\n")
        elif not path.exists() or path.read_text(encoding="utf-8") != text:
            stale = True
            print(
                f"{path} is stale. Run: python -m archviz.graph.schema "
                f"{args.directory.as_posix()}",
                file=sys.stderr,
            )
    return int(stale)


if __name__ == "__main__":
    sys.exit(main())
