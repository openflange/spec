---
spec: openflange.org/pipe/v0.1
id: shout
version: 0.1.0
batch: {maxItems: 10}
inputs:
  in: {kind: text}
outputs:
  out: {kind: records}
implementation:
  type: script
  language: starlark
  path: shout.star
---
# Shout

Implements the [OpenFlange](https://openflange.org/) specification.
