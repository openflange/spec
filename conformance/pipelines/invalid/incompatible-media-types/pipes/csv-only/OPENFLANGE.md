---
spec: openflange.org/pipe/v0.1
id: csv-only
version: 0.1.0
inputs:
  in: {kind: text, mediaTypes: [text/csv]}
outputs:
  out: {kind: text, mediaTypes: [text/csv]}
implementation:
  type: executable
  command: ["./cat.sh"]
  stdin: in
  stdout: out
permissions:
  subprocess: true
---
# CSV only

Accepts and produces only text/csv. Placeholder executable: validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
