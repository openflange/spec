---
spec: openflange.org/pipe/v0.1
id: fail-on-marker
version: 0.1.0
title: Fail on marker
description: Passes items through and fails when it meets the marker item.
license: Apache-2.0
maturity: experimental
scope: record
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
parameters:
  marker: {type: string, default: boom}
implementation:
  type: script
  language: starlark
  path: fail.star
---
# Fail on marker

Implements the [OpenFlange](https://openflange.org/) specification.

Conformance fixture. Emits every item unchanged until an item equal to the
`marker` parameter arrives, then calls `fail()`. Used to check that a failure
after output has been emitted yields the terminal status `failed`, and that
output already emitted is not claimed to be rolled back.
