---
spec: openflange.org/pipe/v0.1
id: join-batch
version: 0.1.0
batch: {maxItems: 10}
inputs:
  left: {kind: records}
  right: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: ["./join"]
permissions:
  subprocess: true
---
# Join

Implements the [OpenFlange](https://openflange.org/) specification.
