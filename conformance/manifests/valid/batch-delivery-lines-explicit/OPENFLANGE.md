---
spec: openflange.org/pipe/v0.1
id: echo-lines
version: 0.1.0
batch: {maxItems: 10, delivery: lines}
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: executable
  command: ["cat"]
permissions:
  subprocess: true
---
# Echo

`delivery: lines` is the default and may be written out.

Implements the [OpenFlange](https://openflange.org/) specification.
