---
spec: openflange.org/pipe/v0.1
id: identity
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: script
  language: starlark
  path: identity.star
---
# Identity

Emits every item unchanged.

Implements the [OpenFlange](https://openflange.org/) specification.
