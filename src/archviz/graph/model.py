"""Dataclasses for the model map: the source of truth for the JSON Schema.

After changing them, regenerate the schema (see README.md) and bump
`MODEL_GRAPH_SCHEMA_VERSION`.
"""

from dataclasses import dataclass
from typing import Literal

# SemVer for the file format, independent of the package version.
MODEL_GRAPH_SCHEMA_VERSION = "0.1.0"

Shape = list[int | str]  # e.g. ['B', 'T', 4096]


@dataclass
class SourceRef:
    file: str
    line: int


@dataclass
class CallInput:
    """One input tensor of a call."""

    shape: Shape
    name: str | None = None  # keyword name; None for positional inputs


@dataclass
class Call:
    """Tensor shapes for one call of a module, flattened in argument order."""

    inputs: list[CallInput]
    outputs: list[Shape]


@dataclass
class Node:
    id: str  # module path; '' is the root
    class_name: str  # Python class, e.g. 'LlamaAttention'
    params: int  # parameters owned, children included
    own_params: int
    children: list[str]
    label: str | None  # inferred role from the vocabulary
    confidence: Literal["recognized", "inferred", "unlabeled"]
    label_source: Literal["inferred", "hint", "none"]
    evidence: list[str]  # human-readable reasons for the label
    source: SourceRef | None
    calls: list[Call]  # first 4 calls
    tied_with: list[str]  # modules sharing parameters


@dataclass
class Edge:
    src: str
    dst: str
    kind: Literal["data", "residual"]
    shape: Shape | None
    origin: Literal["traced", "ast"]


@dataclass
class Range:
    """A run of consecutive children with equal signatures."""

    start: int  # position in the parent's `children`
    count: int


@dataclass
class StackGroup:
    parent: str  # path of the ModuleList or Sequential
    ranges: list[Range]


@dataclass
class Ref:
    """A paper or blog reference, with the same keys as the notes file."""

    kind: Literal["paper", "blog"]
    arxiv: str | None
    url: str | None
    title: str | None
    section: str | None
    eq: str | None


@dataclass
class Note:
    """One notes-file entry. The text is untrusted Markdown."""

    note: str | None  # None when the entry has only refs or a group hint
    refs: list[Ref]
    group: str | None  # label override


@dataclass
class InputSpec:
    """One tensor of the example input."""

    shape: Shape
    dtype: str  # e.g. 'torch.int64'
    name: str | None = None  # keyword name; None for positional inputs


@dataclass
class TierStatus:
    status: Literal["traced", "ast", "unavailable"]
    detail: str | None  # the method that worked, or why the tier is unavailable


@dataclass
class Tiers:
    structure: TierStatus
    shapes: TierStatus
    dataflow: TierStatus


@dataclass
class Meta:
    versions: dict[str, str]  # e.g. {'archviz': ..., 'python': ..., 'torch': ...}
    example_input: list[InputSpec]
    tiers: Tiers
    unresolved: dict[str, list[str]]  # node id to calls the AST could not resolve
    notes_orphans: list[str]  # notes-file keys that match no module


@dataclass
class ModelGraph:
    schema_version: str
    nodes: dict[str, Node]  # keyed by node id
    edges: list[Edge]
    stacks: list[StackGroup]
    notes: dict[str, Note]  # keyed by node id
    meta: Meta
