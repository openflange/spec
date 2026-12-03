---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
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

Code blocks and comments near the link do not hide a visible link.

```sh
printf '%s\n' '"Alice"' | openflange run .
```

<!-- maintainer note: keep the link below -->

Implements the [OpenFlange](https://openflange.org/) specification.
