---
spec: openflange.org/pipe/v0.1
id: passthrough-exec
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: ["./cat.sh"]
  stdin: in
  stdout: out
permissions:
  subprocess: true
---
# Passthrough executable

Copies stdin to stdout in a subprocess; needs the subprocess grant.

Implements the [OpenFlange](https://openflange.org/) specification.
