---
spec: openflange.org/pipe/v0.1
id: split-words
version: 0.1.0
title: Split words
description: Emits every word of every input string; non-strings go to `rejected`.
license: Apache-2.0
batch:
  maxItems: 4
inputs:
  text: {kind: records}
outputs:
  word: {schema: {format: json-schema, definition: {type: string}}}
  rejected: {kind: records, required: false}
implementation:
  type: script
  language: starlark
  path: split.star
---
# Split words

Conformance fixture for batch mode: a slice may yield any number of outputs, on two ports. The script fails if it is ever handed an empty slice or one longer than the declared `maxItems` (4).

Implements the [OpenFlange](https://openflange.org/) specification.
