---
spec: openflange.org/pipe/v0.1
id: tag-record
version: 0.1.0
inputs:
  in: {}
outputs:
  out: {}
parameters:
  code: {type: string, minLength: 2, maxLength: 2, pattern: "^[A-Z]+$", default: "DE"}
  character: {type: string, default: "\U0001F642", minLength: 1, maxLength: 1}
  label: {type: string, maxLength: 0, default: ""}
  slug: {type: string, pattern: "[a-z]", required: true}
implementation:
  type: script
  language: starlark
  path: tag.star
---
# Tag record

String parameters with `minLength`, `maxLength` and `pattern`. Lengths are counted in
Unicode code points: the default of `character` is one code point (four UTF-8 bytes).
`pattern` is unanchored, as in JSON Schema.

Implements the [OpenFlange](https://openflange.org/) specification.
