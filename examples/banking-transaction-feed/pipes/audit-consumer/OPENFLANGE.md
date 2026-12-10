---
spec: openflange.org/pipe/v0.1
id: card-verification-auditor
version: 0.1.0
title: Card Verification Auditor
description: Detects zero-amount card verification probes and unusual activity patterns.
maturity: experimental
inputs:
  transactions:
    kind: records
    description: Posted transactions including zero-amount verification entries.
    schema:
      format: json-schema
      definition:
        type: object
        required: [txId, accountId, amountCents, currency, postedAt, entryKind]
        properties:
          txId: {type: string}
          accountId: {type: string}
          amountCents: {type: integer}
          currency: {type: string}
          postedAt: {type: string}
          entryKind: {type: string}
outputs:
  alerts:
    kind: records
    description: Verification and anomaly audit alerts for compliance review.
    schema:
      format: json-schema
      definition:
        type: object
        required: [accountId, alertType, observedAt]
        properties:
          accountId: {type: string}
          alertType: {type: string}
          observedAt: {type: string}
implementation:
  type: script
  language: starlark
  path: audit.star
---
# Card Verification Auditor

Implements the [OpenFlange](https://openflange.org/) specification.

Consumes posted transactions and emits audit alerts whenever zero-amount verification checks exceed configured thresholds. *(Descriptive manifest-only example: `audit.star` script is intentionally omitted from the specification repository.)*
