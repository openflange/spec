---
spec: openflange.org/pipe/v0.1
id: normalize-and-mask-email
version: 0.1.0
inputs:
  email:
    schema: {format: json-schema, definition: {type: string}}
outputs:
  email:
    schema: {format: json-schema, definition: {type: string}}
  normalized:
    schema: {format: json-schema, definition: {type: string}}
implementation:
  type: pipeline
  path: pipeline.yaml
---
# Normalize and mask email

Declares an output that its pipeline never maps.

Implements the [OpenFlange](https://openflange.org/) specification.
