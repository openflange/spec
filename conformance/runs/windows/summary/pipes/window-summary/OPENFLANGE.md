---
spec: openflange.org/pipe/v0.1
id: window-summary
version: 0.1.0
title: Window summary
description: Emits the count and sum of the numbers in each window.
license: Apache-2.0
maturity: proposed
scope: window
requires: [windows]
inputs:
  windows: {kind: windows}
outputs:
  summary: {kind: records}
implementation:
  type: script
  language: starlark
  path: summary.star
---
# Window summary

Implements the [OpenFlange](https://openflange.org/) specification.

Conformance fixture: a window-scope pipe. Each input item is one window
frame (`{"window": {...}, "items": [...]}`); the output is one record per
frame with the window index, whether it was partial, the item count and the
sum of the items.
