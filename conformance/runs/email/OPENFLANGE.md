---
spec: openflange.org/pipe/v0.1
id: normalize-and-mask-email
version: 0.1.0
title: Normalize and mask email
description: Lower-cases an email address, then masks its local part.
license: Apache-2.0
maturity: experimental
scope: record
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
parameters:
  character:
    type: string
    default: "*"
    minLength: 1
    maxLength: 1
    description: Replacement character; exactly one Unicode code point.
  preserveFirst: {type: integer, default: 1, minimum: 0, maximum: 8, description: Leading code points of the local part to keep.}
  preserveLast: {type: integer, default: 1, minimum: 0, maximum: 8, description: Trailing code points of the local part to keep.}
implementation:
  type: pipeline
  path: pipeline.yaml
---
# Normalize and mask email

Implements the [OpenFlange](https://openflange.org/) specification.

A composite pipe: `lowercase` followed by `mask-email`. The `rejected` output
of `mask-email` is not connected here, so an invalid address fails the run.
See the branching variant in `branching/` for explicit routing of rejected
items. Masking is not anonymisation.
