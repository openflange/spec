---
spec: openflange.org/pipe/v0.1
id: route
version: 0.1.0
cardinality: one-to-one
inputs:
  in: {}
outputs:
  out: {}
  rejected: {required: false}
implementation:
  type: script
  language: starlark
  path: route.star
---
# Route

Declares `cardinality: one-to-one` but has two outputs, so an item can leave
on either: the declaration is only allowed with exactly one input and one
output.

Implements the [OpenFlange](https://openflange.org/) specification.
