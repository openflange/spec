---
spec: openflange.org/pipe/v0.1
id: mask-email
version: 0.1.0
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
  rejected: {required: false}
parameters:
  character: {type: string, default: "*", minLength: 1, maxLength: 1, description: Exactly one Unicode code point.}
  preserveFirst: {type: integer, default: 1, minimum: 0, maximum: 8}
  preserveLast: {type: integer, default: 1, minimum: 0, maximum: 8}
  mode: {type: string, enum: [middle, all], default: middle}
  ratio: {type: number, minimum: 0, maximum: 1, default: 0.5}
  strict: {type: boolean, default: false}
  label: {type: string, required: true}
  tags: {type: array, default: []}
  options: {type: object, default: {}}
implementation:
  type: script
  language: starlark
  path: mask.star
---
# Mask email (parameter bounds)

Parameters with defaults, minimum, maximum, enum and a required parameter without a default.

Implements the [OpenFlange](https://openflange.org/) specification.
