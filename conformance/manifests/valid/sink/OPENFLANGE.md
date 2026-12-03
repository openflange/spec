---
spec: openflange.org/pipe/v0.1
id: null-sink
version: 0.1.0
inputs:
  in: {kind: records}
implementation:
  type: executable
  command: ["./sink.sh"]
  stdin: in
permissions:
  subprocess: true
---
# Null sink

A sink: one input and no outputs.

Implements the [OpenFlange](https://openflange.org/) specification.
