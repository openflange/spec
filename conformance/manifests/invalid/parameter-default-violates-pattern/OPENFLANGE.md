---
spec: openflange.org/pipe/v0.1
id: tag-record
version: 0.1.0
inputs:
  in: {}
outputs:
  out: {}
parameters:
  code: {type: string, default: "de", pattern: "^[A-Z]{2}$"}
implementation:
  type: script
  language: starlark
  path: tag.star
---
# Tag record

The default does not match the pattern.

Implements the [OpenFlange](https://openflange.org/) specification.
