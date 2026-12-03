---
spec: openflange.org/pipe/v0.1
id: identity
version: 0.1.0
inputs:
  in: {kind: records, schema: {format: json-schema, path: ../../schema.json}}
outputs:
  out: {kind: records}
implementation:
  type: script
  language: starlark
  path: identity.star
---
# Identity

Implements the [OpenFlange](https://openflange.org/) specification.
