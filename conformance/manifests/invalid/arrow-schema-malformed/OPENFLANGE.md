---
spec: openflange.org/pipe/v0.1
id: arrow-thing
version: 0.1.0
inputs:
  batches:
    kind: batches
    schema:
      format: arrow
      definition: {type: object}
outputs:
  out: {kind: batches}
implementation:
  type: executable
  command: ["./x"]
  stdin: batches
  stdout: out
---
# Arrow thing

Implements the [OpenFlange](https://openflange.org/) specification.
