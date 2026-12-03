---
spec: openflange.org/pipe/v0.1
id: tag-customer
version: 0.1.0
inputs:
  customers:
    kind: records
    schema: {format: json-schema, path: schemas/customer.schema.json}
outputs:
  customers:
    kind: records
    schema: {format: json-schema, path: schemas/customer.schema.json}
implementation:
  type: script
  language: starlark
  path: src/tag.star
  entrypoint: tag
---
# Tag customer

Port schemas referenced by relative path, script in a subdirectory, explicit entrypoint.

Implements the [OpenFlange](https://openflange.org/) specification.
