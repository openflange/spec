---
spec: openflange.org/pipe/v0.1
id: tag-record
version: 0.1.0
inputs:
  in: {}
outputs:
  out: {}
parameters:
  character: {type: string, default: "**", minLength: 1, maxLength: 1}
implementation:
  type: script
  language: starlark
  path: tag.star
---
# Tag record

The default has two code points but maxLength is 1.

Implements the [OpenFlange](https://openflange.org/) specification.
