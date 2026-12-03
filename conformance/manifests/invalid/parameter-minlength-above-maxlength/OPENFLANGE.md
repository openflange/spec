---
spec: openflange.org/pipe/v0.1
id: tag-record
version: 0.1.0
inputs:
  in: {}
outputs:
  out: {}
parameters:
  code: {type: string, minLength: 3, maxLength: 2}
implementation:
  type: script
  language: starlark
  path: tag.star
---
# Tag record

minLength is greater than maxLength.

Implements the [OpenFlange](https://openflange.org/) specification.
