# Shared Python wheel

Keep reusable functions in the wheel and register datasets in the project. This lets multiple pipelines import the same code without registering each other’s tables.

```mermaid
flowchart TD
    A["shared/sdp_utils"] --> B["Bundle builds one wheel"]
    B --> C["Install in each pipeline environment"]
    C --> D["Driver builds rule expressions"]
    C --> E["Workers run the currency UDF"]
```

## How it works

The [bundle build](../../projects/sources/coupa/databricks.yml#L14-L18) runs `uv build` from the Coupa project. The pipeline’s `libraries` glob loads only its own definitions. Its `environment` installs the wheel built from the repository root.

[quality.py](../../shared/sdp_utils/quality.py) builds SQL predicates. [currency.py](../../shared/sdp_utils/currency.py) contains a plain Python function that [procurement wraps as a UDF](../../projects/sources/coupa/src/procurement/definitions.py#L22-L27).

[resources/procurement.pipeline.yml](../../projects/sources/coupa/resources/procurement.pipeline.yml#L11-L17)

```yaml
root_path: ../src/procurement
libraries:
  - glob:
      include: ../src/procurement/**
environment:
  dependencies:
    - ../dist/sdp_utils-0.2.0-*.whl
```

## In the sample

The order arrives with `' aud '` and leaves Silver as `'AUD'`. This small example exercises worker imports. For simple string clean-up, Spark’s built-in `trim` and `upper` are usually sufficient.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
