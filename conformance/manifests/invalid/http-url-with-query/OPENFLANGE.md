---
spec: openflange.org/pipe/v0.1
id: remote
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: http
  url: "https://pipes.example.com/v1?token=abc"
---
# Remote

Implements the [OpenFlange](https://openflange.org/) specification.
