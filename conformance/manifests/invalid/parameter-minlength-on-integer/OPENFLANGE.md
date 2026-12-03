---
spec: openflange.org/pipe/v0.1
id: tag-record
version: 0.1.0
inputs:
  in: {}
outputs:
  out: {}
parameters:
  count: {type: integer, minLength: 1}
implementation:
  type: script
  language: starlark
  path: tag.star
---
# Tag record

minLength on a parameter that is not a string.

Implements the [OpenFlange](https://openflange.org/) specification.
