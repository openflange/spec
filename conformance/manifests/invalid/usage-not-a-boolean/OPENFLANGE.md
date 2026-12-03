---
spec: openflange.org/pipe/v0.1
id: p
version: 0.1.0
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: executable
  command: ["./p"]
  usage: "yes"
permissions:
  subprocess: true
---
# P

Implements the [OpenFlange](https://openflange.org/) specification.
