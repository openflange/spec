---
spec: openflange.org/pipe/v0.1
id: mask-email
version: 0.1.0
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
  rejected:
    required: false
    description: Invalid inputs as {value, reason}.
    schema:
      format: json-schema
      definition:
        type: object
        required: [value, reason]
        properties:
          value: true
          reason: {type: string}
parameters:
  character: {type: string, default: "*", minLength: 1, maxLength: 1, description: Exactly one Unicode code point.}
  preserveFirst: {type: integer, default: 1, minimum: 0, maximum: 8}
  preserveLast: {type: integer, default: 1, minimum: 0, maximum: 8}
implementation:
  type: script
  language: starlark
  path: mask.star
---
# Mask email

Masks the middle of the local part of an email address. Masking is not anonymisation: the domain and edge characters can still identify a person.

Implements the [OpenFlange](https://openflange.org/) specification.
