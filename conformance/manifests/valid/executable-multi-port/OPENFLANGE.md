---
spec: openflange.org/pipe/v0.1
id: validate-email
version: 0.1.0
title: Validate email
description: Splits records into valid and rejected by their email member.
license: Apache-2.0
inputs:
  records: {kind: records}
  lookup: {kind: records, required: false, description: Optional blocklist of domains.}
outputs:
  valid: {kind: records}
  rejected: {kind: records}
  stats: {kind: records, required: false}
implementation:
  type: executable
  command: ["./validate-email"]
  stdin: records
  stdout: valid
permissions:
  subprocess: true
---
# Validate email

Multi-port executable: `records` on stdin and `valid` on stdout; the other ports use the local HTTP endpoints of the CLI protocol. The executable here is a placeholder; this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
