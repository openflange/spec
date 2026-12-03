---
spec: openflange.org/pipe/v0.1
id: p
version: 0.1.0
batch: {maxItems: 10, delivery: file}
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: executable
  command: ["prog", "{batch.output}"]
---
# P

Implements the [OpenFlange](https://openflange.org/) specification.
