---
spec: openflange.org/pipe/v0.1
id: configurable-mask
version: 0.1.0
inputs:
  email:
    schema: {format: json-schema, definition: {type: string}}
outputs:
  email:
    schema: {format: json-schema, definition: {type: string}}
parameters:
  maskCharacter: {type: string, default: "#"}
  keep: {type: integer, default: 2, minimum: 0, maximum: 4}
implementation:
  type: pipeline
  path: pipeline.yaml
---
# Configurable mask

A composite whose parameters are bound to its node parameters.

Implements the [OpenFlange](https://openflange.org/) specification.
