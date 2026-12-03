---
spec: openflange.org/pipe/v0.1
id: domain-of
version: 0.1.0
title: Domain of
description: Extracts the domain of an email address.
license: Apache-2.0
cardinality: one-to-one
deterministic: true
requires: [batch]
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

Batch mode composes with `cardinality: one-to-one`: every slice yields exactly as many outputs as it has inputs. Listing the feature `batch` in `requires` is permitted but not needed.

Implements the [OpenFlange](https://openflange.org/) specification.
