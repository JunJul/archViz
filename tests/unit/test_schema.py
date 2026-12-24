"""Checks on the generated JSON Schema and the command that writes it."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from archviz.graph import schema
from archviz.graph.model import MODEL_GRAPH_SCHEMA_VERSION, ModelGraph

COMMITTED = Path(__file__).parents[2] / "schema"


def test_committed_schema_is_current() -> None:
    assert schema.main([str(COMMITTED), "--check"]) == 0


def test_check_fails_when_a_dataclass_changes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    @dataclass
    class Changed(ModelGraph):
        new_field: int

    name = "modelgraph.schema.json"
    assert schema.main([str(tmp_path)]) == 0
    before = (tmp_path / name).read_bytes()
    Changed.__name__ = "ModelGraph"  # only the added field differs
    monkeypatch.setitem(schema.SCHEMAS, name, (Changed, MODEL_GRAPH_SCHEMA_VERSION))

    assert schema.main([str(tmp_path), "--check"]) == 1
    assert "is stale" in capsys.readouterr().err
    assert (tmp_path / name).read_bytes() == before

    assert schema.main([str(tmp_path)]) == 0
    assert schema.main([str(tmp_path), "--check"]) == 0


def test_check_fails_when_the_file_is_missing(tmp_path: Path) -> None:
    assert schema.main([str(tmp_path), "--check"]) == 1


def test_field_types_map_to_json_schema() -> None:
    defs = schema.json_schema(ModelGraph, "0.0.0")["$defs"]
    edge = defs["Edge"]["properties"]
    assert edge["kind"] == {"type": "string", "enum": ["data", "residual"]}
    assert edge["shape"] == {
        "anyOf": [
            {
                "type": "array",
                "items": {"anyOf": [{"type": "integer"}, {"type": "string"}]},
            },
            {"type": "null"},
        ]
    }
    assert defs["ModelGraph"]["properties"]["nodes"] == {
        "type": "object",
        "additionalProperties": {"$ref": "#/$defs/Node"},
    }


def test_unsupported_type_is_an_error() -> None:
    @dataclass
    class Bad:
        value: set[str]

    with pytest.raises(TypeError, match="no JSON Schema mapping"):
        schema.json_schema(Bad, "0.0.0")


def _objects(value: Any) -> Iterator[dict[str, Any]]:
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from _objects(child)


def test_schema_allows_unknown_fields() -> None:
    generated = schema.json_schema(ModelGraph, "0.0.0")
    for definition in generated["$defs"].values():
        assert "additionalProperties" not in definition
    for obj in _objects(generated):
        assert obj.get("additionalProperties") is not False
        assert "unevaluatedProperties" not in obj


def test_schema_version_is_semver() -> None:
    assert re.fullmatch(
        r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", MODEL_GRAPH_SCHEMA_VERSION
    )
