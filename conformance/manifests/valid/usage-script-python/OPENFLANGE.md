---
spec: openflange.org/pipe/v0.1
id: label
version: 0.1.0
title: Label
description: Placeholder for a Python script that reports usage counters.
license: Apache-2.0
inputs:
  records: {kind: records}
outputs:
  records: {kind: records}
implementation:
  type: script
  language: python
  path: label.py
  usage: true
permissions:
  subprocess: true
---
# Label

`usage: true` on a script that runs as a subprocess (CLI specification, section 5.3). Validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
