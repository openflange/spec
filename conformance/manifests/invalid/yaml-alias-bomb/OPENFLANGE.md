---
spec: openflange.org/pipe/v0.1
id: bomb
version: 0.1.0
x-acme-a: &a ["lol", "lol", "lol", "lol", "lol", "lol", "lol", "lol", "lol"]
x-acme-b: &b [*a, *a, *a, *a, *a, *a, *a, *a, *a]
x-acme-c: &c [*b, *b, *b, *b, *b, *b, *b, *b, *b]
x-acme-d: &d [*c, *c, *c, *c, *c, *c, *c, *c, *c]
x-acme-e: [*d, *d, *d, *d, *d, *d, *d, *d, *d]
inputs:
  text: {kind: values}
outputs:
  text: {kind: values}
implementation:
  type: expression
  language: starlark
  expression: text
---
# Bomb

Implements the [OpenFlange](https://openflange.org/) specification.
