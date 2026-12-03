---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: wasm
  module: lowercase.wasm
---
# Lowercase

Implements the [OpenFlange](https://openflange.org/) specification.
