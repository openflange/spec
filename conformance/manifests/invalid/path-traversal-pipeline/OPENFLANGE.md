---
spec: openflange.org/pipe/v0.1
id: composite
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: pipeline
  path: ../pipeline.yaml
---
# Composite

Implements the [OpenFlange](https://openflange.org/) specification.
