# Decisions

One dated line per settled decision, in the form `YYYY-MM-DD: <spec ID, if any> <decision>`.

- 2026-12-23: D1 CI covers Python 3.10 to 3.12.
- 2026-12-23: D2 CI covers the latest two PyTorch minors, 2.15 and 2.16 today.
- 2026-12-23: D3 The license is Apache-2.0.
- 2026-12-23: D4 The repository is public from M0.
- 2026-12-23: D14 `torch` is the only required dependency.
- 2026-12-23: D17 The package is named `archviz` on PyPI if the name is free.
- 2026-12-23: D22 v1 has no telemetry.
- 2026-12-23: D24 One agent session per slice, and the owner reviews core modules.
- 2026-12-23: D1 (revised) CI covers Python 3.11 and 3.12, and 3.11 is the floor, because PyTorch 2.15 and 2.16 have no Python 3.10 builds.
- 2026-12-23: `Call` inputs and `InputSpec` carry an optional argument name, which is null for positional inputs.
- 2026-12-23: `Note` has one text field, `note`, and no separate comment field.
- 2026-12-23: `ModelGraph` JSON has no timestamps, so it is byte-for-byte reproducible.
