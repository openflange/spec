---
spec: openflange.org/pipe/v0.1
id: mask-email
version: 0.1.0
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
parameters:
  character: {type: string, default: "*"}
  preserveFirst: {type: integer, default: 1}
  preserveLast: {type: integer, default: 1}
implementation:
  type: script
  language: starlark
  path: mask.star
---
# Mask email
Implements the [OpenFlange](https://openflange.org/) specification.
