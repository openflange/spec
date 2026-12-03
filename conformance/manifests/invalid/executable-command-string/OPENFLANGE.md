---
spec: openflange.org/pipe/v0.1
id: shelly
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: "cat | sort"
---
# Shelly

Implements the [OpenFlange](https://openflange.org/) specification.
