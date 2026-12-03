---
spec: openflange.org/pipe/v0.1
id: join-lookup
version: 0.1.0
description: Enriches records with the matching lookup row. Two required inputs.
inputs:
  records: {kind: records}
  lookup: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: ["./join.sh"]
  stdin: records
  stdout: out
permissions:
  subprocess: true
---
# Join lookup

A two-input pipe. The executable is a placeholder: this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
