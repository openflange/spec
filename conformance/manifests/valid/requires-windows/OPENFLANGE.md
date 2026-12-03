---
spec: openflange.org/pipe/v0.1
id: window-count
version: 0.1.0
maturity: proposed
scope: window
requires: [windows]
inputs:
  windows: {kind: windows}
outputs:
  counts: {kind: records}
implementation:
  type: script
  language: starlark
  path: count.star
---
# Window count

A window-scope pipe: consumes window frames and emits one record per window. It requires the `windows` feature.

Implements the [OpenFlange](https://openflange.org/) specification.
