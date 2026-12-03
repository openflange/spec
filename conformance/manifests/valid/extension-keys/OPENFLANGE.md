---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
x-acme-owner: data-platform
x-acme-review: {approved: true, by: [alice, bob]}
inputs:
  text:
    schema: {format: json-schema, definition: {type: string}}
    x-acme-pii: true
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
parameters:
  locale: {type: string, default: und, x-acme-ui: dropdown}
implementation:
  type: expression
  language: starlark
  expression: text.lower()
  x-acme-cost: low
---
# Lowercase with extensions

Namespaced `x-` keys are accepted at the top level and inside ports, parameters and the implementation.

Implements the [OpenFlange](https://openflange.org/) specification.
