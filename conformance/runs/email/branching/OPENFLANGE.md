---
spec: openflange.org/pipe/v0.1
id: normalize-and-mask-email-branching
version: 0.1.0
title: Normalize and mask email (branching)
description: Emits both the normalised and the masked address; rejected items are an optional output.
license: Apache-2.0
maturity: experimental
scope: record
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  masked: {schema: {format: json-schema, definition: {type: string}}}
  normalized: {schema: {format: json-schema, definition: {type: string}}}
  rejected:
    kind: records
    required: false
    description: 'Invalid addresses as {"value": <normalised input>, "reason": <text>}.'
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
# Normalize and mask email (branching)

Implements the [OpenFlange](https://openflange.org/) specification.

`lowercase` runs once; its output `text` is broadcast to two consumers: the
`mask` node and the pipeline output `normalized`. `mask.outputs.rejected` is
exposed as the optional pipeline output `rejected`; when the consumer does
not connect it, an invalid address fails the run. Masking is not
anonymisation.
