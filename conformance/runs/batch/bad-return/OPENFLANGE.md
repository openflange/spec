---
spec: openflange.org/pipe/v0.1
id: bad-return
version: 0.1.0
title: Bad return
description: Returns a single item instead of a list of items.
license: Apache-2.0
batch:
  maxItems: 10
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
parameters:
  mode: {type: string, default: list, enum: [list, tuple, none, emit, scalar, dict]}
implementation:
  type: script
  language: starlark
  path: bad.star
---
# Bad return

Conformance fixture. `process_batch` must return `None` or a list of output items (pipe/v0.1 section 9.5); this script returns one string when its parameter says so.

Implements the [OpenFlange](https://openflange.org/) specification.
