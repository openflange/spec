---
spec: openflange.org/pipe/v0.1
id: tidy-file
version: 0.1.0
cardinality: one-to-one
batch:
  maxItems: 50000
  maxWaitMs: 1000
  delivery: file
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: script
  language: python
  path: tidy.py
permissions:
  subprocess: true
---
# Tidy (batch files)

File delivery to a long-running process: for every batch the runner writes `{"input", "output", "items"}` on standard input and the script answers `{"ok": true}` (CLI specification, section 5.2). Validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
