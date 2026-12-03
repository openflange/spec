---
spec: openflange.org/pipe/v0.1
id: upper
version: 0.1.0
title: Upper
description: Upper-cases strings, a whole slice per call of the vectorised toupper.
license: Apache-2.0
cardinality: one-to-one
batch:
  maxItems: 1000
  maxWaitMs: 200
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: script
  language: r
  path: upper.R
permissions:
  subprocess: true
---
# Upper

Batch mode on a `script` in R (sugar for an executable): one JSON array per line in, one per line out. A runner without Rscript reports `E_UNSUPPORTED` and counts this case as skipped; the fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
