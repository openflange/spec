---
spec: openflange.org/pipe/v0.1
id: uppercase
version: 0.1.0
title: Uppercase
scope: record
cardinality: one-to-one
deterministic: true
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: expression
  language: starlark
  expression: text.upper()
---
# Uppercase

A function-like pipe: one input, one output, record scope, `cardinality:
one-to-one` and `deterministic: true`. Hosts may call it as a scalar function.

Implements the [OpenFlange](https://openflange.org/) specification.
