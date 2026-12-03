---
spec: openflange.org/pipe/v0.1
id: one-to-one-violation
version: 0.1.0
title: One-to-one violation
description: Declares one-to-one but drops or duplicates marked items.
license: Apache-2.0
cardinality: one-to-one
batch:
  maxItems: 5
inputs:
  in: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  out: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: script
  language: starlark
  path: violate.star
---
# One-to-one violation

Conformance fixture. Upper-cases strings, but drops the item `"drop"` and emits the item `"twice"` twice, violating its declared `cardinality: one-to-one`. In batch mode the rule is checked per slice: a slice must yield exactly as many outputs as it has inputs.

Implements the [OpenFlange](https://openflange.org/) specification.
