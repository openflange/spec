---
spec: openflange.org/pipe/v0.1
id: tag-record
version: 0.1.0
inputs:
  in: {}
outputs:
  out: {}
parameters:
  code: {type: string, pattern: "([A-Z]"}
implementation:
  type: script
  language: starlark
  path: tag.star
---
# Tag record

The pattern is not a valid regular expression.

Implements the [OpenFlange](https://openflange.org/) specification.
