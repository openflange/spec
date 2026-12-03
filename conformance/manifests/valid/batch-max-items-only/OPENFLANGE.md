---
spec: openflange.org/pipe/v0.1
id: domain-of
version: 0.1.0
title: Domain of
description: Extracts the domain of an email address.
license: Apache-2.0
batch: {maxItems: 1}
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

`maxWaitMs` defaults to 0 (the runner never waits); `maxItems: 1` is the smallest legal declaration.

Implements the [OpenFlange](https://openflange.org/) specification.
