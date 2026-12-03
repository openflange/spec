---
spec: openflange.org/pipe/v0.1
id: awk-double
version: 0.1.0
batch:
  maxItems: 1000
  delivery: file
inputs:
  numbers: {kind: values}
outputs:
  numbers: {kind: values}
implementation:
  type: executable
  command: ["awk", "{{ print $0 * 2 }", "{batch.input}"]
permissions:
  subprocess: true
---
# Double (awk)

`{{` is a literal brace in the command of a pipe with file delivery; without `{batch.output}` the batch output is read from standard output.

Implements the [OpenFlange](https://openflange.org/) specification.
