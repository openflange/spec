---
spec: openflange.org/pipe/v0.1
id: counter-source
version: 0.1.0
outputs:
  out: {kind: values, schema: {format: json-schema, definition: {type: integer}}}
parameters:
  count: {type: integer, default: 10, minimum: 0}
implementation:
  type: executable
  command: ["./generate.sh"]
  stdout: out
permissions:
  subprocess: true
---
# Counter source

A source: no inputs and one output.

Implements the [OpenFlange](https://openflange.org/) specification.
