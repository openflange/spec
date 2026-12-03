---
spec: openflange.org/pipe/v0.1
id: count-chars
version: 0.1.0
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  length: {schema: {format: json-schema, definition: {type: integer}}}
implementation:
  type: expression
  language: starlark
  expression: len(list(text.codepoints()))
---
# Count characters

Emits the number of Unicode code points of each string.

Implements the [OpenFlange](https://openflange.org/) specification.
