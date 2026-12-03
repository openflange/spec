---
spec: openflange.org/pipe/v0.1
id: json-roundtrip
version: 0.1.0
title: JSON round trip
description: Parses NDJSON text into items and formats them back to text.
license: Apache-2.0
maturity: experimental
inputs:
  text: {kind: text}
outputs:
  text: {kind: text}
implementation:
  type: pipeline
  path: pipeline.yaml
---
# JSON round trip

Implements the [OpenFlange](https://openflange.org/) specification.

Conformance fixture: `std:json-parse` followed by `std:json-format`. Compact
NDJSON text must come back byte for byte, including numbers that do not fit
64-bit types.
