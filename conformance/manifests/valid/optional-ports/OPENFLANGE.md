---
spec: openflange.org/pipe/v0.1
id: enrich
version: 0.1.0
inputs:
  records: {kind: records, required: true}
  lookup: {kind: records, required: false, description: Optional reference data.}
outputs:
  out: {kind: records}
  stats: {kind: records, required: false, description: Optional counters.}
implementation:
  type: executable
  command: ["./enrich.sh"]
  stdin: records
  stdout: out
permissions:
  subprocess: true
---
# Enrich

One optional input and one optional output next to the required ports.

Implements the [OpenFlange](https://openflange.org/) specification.
