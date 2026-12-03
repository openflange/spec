---
spec: openflange.org/pipe/v0.1
id: upper-file
version: 0.1.0
batch:
  maxItems: 50000
  delivery: file
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: executable
  command: ["sh", "-c", "tr a-z A-Z < {batch.input} > {batch.output}"]
permissions:
  subprocess: true
---
# Upper (one process per batch)

The command contains `{batch.input}`, so it is started once per batch with the paths substituted (CLI specification, section 5.2). Validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
