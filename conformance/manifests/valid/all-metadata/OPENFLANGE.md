---
spec: openflange.org/pipe/v0.1
id: fetch-rates
version: 1.2.3
title: Fetch exchange rates
description: Enriches records with exchange rates from a remote API.
license: MIT OR Apache-2.0
keywords: [finance, enrichment, http]
maturity: experimental
scope: record
requires: []
inputs:
  records:
    kind: records
    required: true
    description: Records with a `currency` member.
    mediaTypes: [application/x-ndjson, application/jsonl]
    schema:
      format: json-schema
      definition:
        type: object
        required: [currency]
        properties:
          currency: {type: string}
outputs:
  records:
    kind: records
    description: Input records plus `rate`.
  rejected:
    kind: records
    required: false
parameters:
  base: {type: string, default: EUR, description: Base currency.}
  timeoutMs: {type: integer, default: 5000, minimum: 1, maximum: 60000}
implementation:
  type: executable
  command: [python3, fetch_rates.py]
  stdin: records
  stdout: records
  env:
    PYTHONUNBUFFERED: "1"
permissions:
  network: ["api.example.com:443"]
  filesystem: {read: ["./data"], write: []}
  subprocess: true
  environment: ["HOME"]
  secrets: ["RATES_API_KEY"]
  remoteData: ["api.example.com"]
---
# Fetch exchange rates

Every optional metadata field and every permission category is present. The host and the script are documentation placeholders; this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
