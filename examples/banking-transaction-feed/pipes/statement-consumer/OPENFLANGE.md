---
spec: openflange.org/pipe/v0.1
id: statement-exporter
version: 0.1.0
title: Statement Exporter
description: Formats normalized ledger entries into monthly customer statement lines.
maturity: experimental
inputs:
  ledgerEntries:
    kind: records
    description: Normalized monetary entries using nested currency and minor-unit fields.
    schema:
      format: json-schema
      definition:
        type: object
        required: [referenceId, accountRef, monetaryAmount, bookedAt]
        properties:
          referenceId: {type: string}
          accountRef: {type: string}
          monetaryAmount:
            type: object
            required: [minorUnits, currencyCode]
            properties:
              minorUnits: {type: integer}
              currencyCode: {type: string}
          bookedAt: {type: string}
outputs:
  statementLines:
    kind: records
    description: Formatted customer statement rows.
    schema:
      format: json-schema
      definition:
        type: object
        required: [accountRef, lineTotalMinorUnits, currencyCode]
        properties:
          accountRef: {type: string}
          lineTotalMinorUnits: {type: integer}
          currencyCode: {type: string}
implementation:
  type: script
  language: starlark
  path: statement.star
---
# Statement Exporter

Implements the [OpenFlange](https://openflange.org/) specification.

Consumes normalized ledger entries and emits statement line items. Zero-amount entries are optional. *(Descriptive manifest-only example: `statement.star` script is intentionally omitted from the specification repository.)*
