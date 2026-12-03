---
spec: openflange.org/pipe/v0.1
id: p
version: 0.1.0
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: script
  language: starlark
  path: p.star
  usage: true
---
# P

Implements the [OpenFlange](https://openflange.org/) specification.
