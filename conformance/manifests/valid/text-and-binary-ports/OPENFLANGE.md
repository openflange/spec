---
spec: openflange.org/pipe/v0.1
id: gzip
version: 0.1.0
inputs:
  text: {kind: text}
outputs:
  bytes: {kind: binary, mediaTypes: [application/gzip]}
implementation:
  type: executable
  command: [gzip, -c]
  stdin: text
  stdout: bytes
permissions:
  subprocess: true
---
# Gzip

A `text` input and a `binary` output. `command[0]` without a slash is looked up on PATH.

Implements the [OpenFlange](https://openflange.org/) specification.
