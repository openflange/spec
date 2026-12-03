---
spec: openflange.org/pipe/v0.1
id: ticker
version: 0.1.0
batch: {maxItems: 10}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: ["./ticker"]
permissions:
  subprocess: true
---
# Ticker

Implements the [OpenFlange](https://openflange.org/) specification.
