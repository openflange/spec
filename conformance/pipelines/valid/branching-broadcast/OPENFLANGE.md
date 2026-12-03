---
spec: openflange.org/pipe/v0.1
id: normalize-and-mask-email-branching
version: 0.1.0
inputs:
  email:
    schema: {format: json-schema, definition: {type: string}}
outputs:
  masked:
    schema: {format: json-schema, definition: {type: string}}
  normalized:
    schema: {format: json-schema, definition: {type: string}}
  rejected:
    required: false
    description: Invalid inputs as {value, reason}.
implementation:
  type: pipeline
  path: pipeline.yaml
---
# Normalize and mask email (branching)

Two consumers reference `lowercase.outputs.text`: that is a broadcast, and lowercase runs once.

Implements the [OpenFlange](https://openflange.org/) specification.
