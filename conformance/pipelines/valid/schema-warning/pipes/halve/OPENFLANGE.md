---
spec: openflange.org/pipe/v0.1
id: halve
version: 0.1.0
inputs:
  value: {schema: {format: json-schema, definition: {type: number}}}
outputs:
  value: {schema: {format: json-schema, definition: {type: number}}}
implementation:
  type: expression
  language: starlark
  expression: value / 2
---
# Halve

Divides each number by two.

Implements the [OpenFlange](https://openflange.org/) specification.
