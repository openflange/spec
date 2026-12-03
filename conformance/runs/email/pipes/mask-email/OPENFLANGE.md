---
spec: openflange.org/pipe/v0.1
id: mask-email
version: 0.1.0
title: Mask email
description: Masks the middle of the local part of an email address and keeps the domain.
license: Apache-2.0
maturity: experimental
scope: record
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
  rejected:
    kind: records
    required: false
    description: 'Invalid inputs as {"value": <input>, "reason": <text>}. If not connected, an invalid input fails the run.'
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
  type: script
  language: starlark
  path: mask.star
---
# Mask email

Implements the [OpenFlange](https://openflange.org/) specification.

Splits each address on its last `@`. An input is valid when it is a string
with exactly one `@`, a non-empty local part, a non-empty domain and no
whitespace. Lengths are counted in Unicode code points.

- Local part longer than `preserveFirst + preserveLast`: the first
  `preserveFirst` and last `preserveLast` code points are kept and every code
  point in between is replaced by `character`.
- Shorter local parts are replaced entirely (the local part is never
  revealed in full).
- The domain is unchanged. Case is not changed (compose with `lowercase`).
- Invalid inputs are not masked. They are emitted on `rejected` as
  `{"value": <input>, "reason": "..."}`; if `rejected` is not connected the
  run fails with `E_RUNTIME`. Nothing is dropped silently.

**Masking is not anonymisation.** The domain and the preserved edge
characters remain visible and can still identify a person. Do not treat the
output as anonymous data.
