# archViz

## Development

archViz needs Python 3.11 or newer. In a virtual environment, with pip 25.1 or newer:

```
python -m pip install -e . --group dev
ruff check .
ruff format --check .
mypy
pytest
```

Tests that need a GPU carry `@pytest.mark.gpu`. Skip them with `pytest -m "not gpu"`.

The JSON Schema in `schema/` is generated from the dataclasses in `src/archviz/graph/model.py`. After changing them, regenerate it from the repository root:

```
python -m archviz.graph.schema schema
```

CI fails if the committed schema is stale.
