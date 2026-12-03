---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
inputs:
  text: &port {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: *port
implementation:
  type: expression
  language: starlark
  expression: text.lower()
---
# Lowercase

Implements the [OpenFlange](https://openflange.org/) specification.
