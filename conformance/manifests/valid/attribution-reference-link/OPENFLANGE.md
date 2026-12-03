---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: expression
  language: starlark
  expression: text.lower()
---
# Lowercase

The attribution uses a reference-style link.

Implements the [OpenFlange][of] specification.

[of]: https://openflange.org/
