---
spec: openflange.org/pipe/v0.1
id: passthrough
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: [cat]
  stdin: records
  stdout: out
---
# Passthrough

Implements the [OpenFlange](https://openflange.org/) specification.
