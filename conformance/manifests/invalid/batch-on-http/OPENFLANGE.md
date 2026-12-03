---
spec: openflange.org/pipe/v0.1
id: validate-email-remote-batch
version: 0.1.0
batch: {maxItems: 32}
inputs:
  records: {kind: records}
outputs:
  valid: {kind: records}
  rejected: {kind: records}
implementation:
  type: http
  url: https://pipes.example.com/v1
  pipe: validate-email
permissions:
  network: ["pipes.example.com:443"]
  remoteData: ["pipes.example.com"]
---
# Validate email (remote)

Runs on a remote HTTP Pipe Protocol server. Record data leaves the machine, which the manifest declares with `remoteData`. The host is a documentation placeholder.

Implements the [OpenFlange](https://openflange.org/) specification.
