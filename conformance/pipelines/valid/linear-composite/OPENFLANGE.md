---
spec: openflange.org/pipe/v0.1
id: normalize-and-mask-email
version: 0.1.0
inputs:
  email:
    schema:
      format: json-schema
      definition: {type: string}
outputs:
  email:
    schema:
      format: json-schema
      definition: {type: string}
implementation:
  type: pipeline
  path: pipeline.yaml
---
# Normalize and mask email

Lower-cases an email address and masks the middle of its local part. Masking is not anonymisation.

Implements the [OpenFlange](https://openflange.org/) specification.
