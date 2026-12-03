---
spec: openflange.org/pipe/v0.1
id: domain-of
version: 0.1.0
title: Domain of
description: Extracts the domain of an email address.
license: Apache-2.0
cardinality: one-to-one
deterministic: true
batch:
  maxItems: 100
  maxWaitMs: 50
inputs:
  email: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  domain: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: script
  language: starlark
  path: domain.star
---
# Domain of

Conformance fixture for batch mode (pipe/v0.1 section 5.7): a one-to-one Starlark script called once per slice.

Implements the [OpenFlange](https://openflange.org/) specification.
