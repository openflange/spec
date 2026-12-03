---
spec: openflange.org/pipe/v0.1
id: merge-optional-input
version: 0.1.0
title: Merge with an optional input
description: Concatenates a required and an optional input.
license: Apache-2.0
maturity: experimental
requires: [variadic]
inputs:
  main: {kind: records}
  extra: {kind: records, required: false, description: Appended after `main` when connected.}
outputs:
  out: {kind: records}
implementation:
  type: pipeline
  path: pipeline.yaml
---
# Merge with an optional input

Implements the [OpenFlange](https://openflange.org/) specification.

Conformance fixture: the optional external input `extra` feeds a variadic
`std:merge` (mode `concat`) together with the required input `main`. When
`extra` is disconnected it contributes no items.
