"""Checks that serialization is deterministic."""

import json

import pytest

from archviz.graph.model import (
    MODEL_GRAPH_SCHEMA_VERSION,
    Call,
    CallInput,
    Edge,
    InputSpec,
    Meta,
    ModelGraph,
    Node,
    Note,
    Range,
    Ref,
    SourceRef,
    StackGroup,
    Tiers,
    TierStatus,
)
from archviz.graph.serialize import to_json


def _node(id: str, children: list[str]) -> Node:
    return Node(
        id=id,
        class_name="Block",
        params=8,
        own_params=0,
        children=children,
        label=None,
        confidence="unlabeled",
        label_source="none",
        evidence=[],
        source=SourceRef(file="model.py", line=3),
        calls=[
            Call(
                inputs=[
                    CallInput(["B", 4]),
                    CallInput(["B", "T"], name="attention_mask"),
                    CallInput(["B", "T"], name="token_type_ids"),
                ],
                outputs=[["B", 4]],
            )
        ],
        tied_with=[],
    )


def _graph(*, reverse: bool = False) -> ModelGraph:
    """Build one graph, optionally inserting dictionary keys in reverse."""
    ids = ["", "layers", "layers.2", "layers.10"]
    children = {"": ["layers"], "layers": ["layers.2", "layers.10"]}
    versions = [("torch", "2.16.0"), ("archviz", "0.1.0")]
    ref = Ref("paper", "2305.13245", None, None, "3.1", "2")
    if reverse:
        ids.reverse()
        versions.reverse()
    return ModelGraph(
        schema_version=MODEL_GRAPH_SCHEMA_VERSION,
        nodes={id: _node(id, children.get(id, [])) for id in ids},
        edges=[Edge("layers.2", "layers.10", "data", ["B", 4], "traced")],
        stacks=[StackGroup("layers", [Range(start=0, count=2)])],
        notes={"layers.2": Note(note="caf\u00e9", refs=[ref], group=None)},
        meta=Meta(
            versions=dict(versions),
            example_input=[
                InputSpec([2, 4], "torch.float32"),
                InputSpec([2, 3], "torch.int64", name="attention_mask"),
            ],
            tiers=Tiers(
                structure=TierStatus("traced", None),
                shapes=TierStatus("traced", None),
                dataflow=TierStatus("unavailable", "export failed"),
            ),
            unresolved={},
            notes_orphans=[],
        ),
    )


def test_insertion_order_does_not_change_the_bytes() -> None:
    assert to_json(_graph()).encode() == to_json(_graph(reverse=True)).encode()


def test_keys_are_sorted_and_lists_keep_their_order() -> None:
    data = json.loads(to_json(_graph()))
    assert list(data) == sorted(data)
    assert list(data["nodes"]) == sorted(data["nodes"])
    assert data["nodes"]["layers"]["children"] == ["layers.2", "layers.10"]


def test_call_inputs_keep_their_names() -> None:
    data = json.loads(to_json(_graph()))
    assert data["nodes"][""]["calls"][0]["inputs"] == [
        {"name": None, "shape": ["B", 4]},
        {"name": "attention_mask", "shape": ["B", "T"]},
        {"name": "token_type_ids", "shape": ["B", "T"]},
    ]


def test_example_inputs_keep_their_names() -> None:
    data = json.loads(to_json(_graph()))
    assert data["meta"]["example_input"] == [
        {"name": None, "shape": [2, 4], "dtype": "torch.float32"},
        {"name": "attention_mask", "shape": [2, 3], "dtype": "torch.int64"},
    ]


def test_output_is_ascii_and_round_trips_text() -> None:
    text = to_json(_graph())
    assert text.isascii()
    assert json.loads(text)["notes"]["layers.2"]["note"] == "caf\u00e9"


def test_non_finite_numbers_are_rejected() -> None:
    graph = _graph()
    graph.nodes[""].params = float("nan")  # type: ignore[assignment]
    with pytest.raises(ValueError):
        to_json(graph)
