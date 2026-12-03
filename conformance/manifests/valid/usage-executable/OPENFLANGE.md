---
spec: openflange.org/pipe/v0.1
id: summarise
version: 0.1.0
title: Summarise
description: Placeholder for an executable that calls a language model and reports its token counts.
license: Apache-2.0
inputs:
  records: {kind: records}
outputs:
  summary: {kind: text}
implementation:
  type: executable
  command: ["./summarise"]
  usage: true
permissions:
  subprocess: true
---
# Summarise

`usage: true` asks the runner for the usage reporting endpoint (CLI specification, section 5.3) although the pipe has no additional ports. The executable here is a placeholder; this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
