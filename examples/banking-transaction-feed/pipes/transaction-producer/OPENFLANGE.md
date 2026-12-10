---
spec: openflange.org/pipe/v0.1
id: banking-transaction-producer
version: 0.1.0
title: Banking Transaction Producer
description: Emits posted banking transactions and pending authorization holds.
maturity: experimental
outputs:
  transactions:
    kind: records
    description: Posted account transactions including zero-amount verification checks.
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
  pendingHolds:
    kind: records
    required: false
    description: Pre-authorization holds sharing the same wire shape as transactions.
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
implementation:
  type: http
  url: https://pipes.example.com/banking/v1
  pipe: banking-transaction-producer
permissions:
  network: ["pipes.example.com:443"]
  remoteData: ["pipes.example.com"]
---
# Banking Transaction Producer

Implements the [OpenFlange](https://openflange.org/) specification.

Emits posted ledger transactions on `transactions` (preserving zero-amount verification entries) and optional pre-authorization holds on `pendingHolds`.
