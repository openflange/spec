---
spec: openflange.org/pipe/v0.1
id: native-enrich
version: 0.1.0
batch: {maxItems: 100}
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: builtin
  name: "builtin:example/enrich"
---
# Native enrich

Implements the [OpenFlange](https://openflange.org/) specification.
