---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 1.0.0-rc.1+build.5
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: expression
  language: starlark
  expression: text.lower()
---
# Lowercase

A SemVer 2.0 version with pre-release and build metadata.

Implements the [OpenFlange](https://openflange.org/) specification.
