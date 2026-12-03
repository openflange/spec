---
spec: openflange.org/pipe/v0.1
id: double
version: 0.1.0
inputs:
  value: {schema: {format: json-schema, definition: {type: integer}}}
outputs:
  value: {schema: {format: json-schema, definition: {type: integer}}}
implementation:
  type: expression
  language: starlark
  expression: value * 2
---
# Double

Doubles each integer.

Implements the [OpenFlange](https://openflange.org/) specification.
