"""Deterministic JSON output for the shared data model."""

import json
from dataclasses import asdict

from archviz.graph.model import ModelGraph


def to_json(graph: ModelGraph) -> str:
    """Serialize a graph so that equal graphs give identical ASCII bytes.

    Object keys are sorted. Lists keep their order, which carries meaning.
    """
    return json.dumps(
        asdict(graph), sort_keys=True, separators=(",", ":"), allow_nan=False
    )
