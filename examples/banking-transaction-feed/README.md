# Banking Transaction Feed Example

This example demonstrates OpenFlange **descriptive flows and semantic contracts** (`openflange.org/flow/v0.1`, RFC 0005) alongside standard executable pipe manifests (`openflange.org/pipe/v0.1`).

## Scenario

A core banking ledger produces a stream of posted transactions (`amountCents` in integer minor units). Downstream consumers react differently to zero-amount entries (`amountCents == 0`, such as $0 card-verification authorizations and balance checks):

1. **Card Verification Auditor** (`pipes/audit-consumer/OPENFLANGE.md`) relies on zero-amount transactions (`includeZeroValues: true`) to verify card probes and dormant-account checks.
2. **Statement Exporter** (`pipes/statement-consumer/OPENFLANGE.md`) consumes a structurally different schema (`monetaryAmount: {minorUnits, currencyCode}`) mapped to the same MeaningGraph `transaction-amount` concept (**different-schema / same-meaning**) and treats zero-amount entries as optional (`includeZeroValues: optional`).
3. **Pending Holds** (`core-banking-ledger.outputs.pendingHolds`) shares an identical JSON Schema with `transactions` yet carries a distinct MeaningGraph concept (`authorization-hold` vs `posted-transaction` — **same-schema / different-meaning**).

## Files

- [`current.flow.yaml`](current.flow.yaml) — `mode: declared` baseline where zero-amount transactions pass through intact (`compatible`, Rehearse verification passing).
- [`proposed-filter-zero.flow.yaml`](proposed-filter-zero.flow.yaml) — `mode: proposed` change introducing a zero-amount filter (`amountCents != 0`), surfacing a breaking `completeness` incompatibility, downstream `changePropagation` into SpecsCore REQs and human compliance review, and invalidated verification evidence before merge.
- [`pipes/transaction-producer/OPENFLANGE.md`](pipes/transaction-producer/OPENFLANGE.md) — Producer pipe manifest (`openflange.org/pipe/v0.1`).
- [`pipes/audit-consumer/OPENFLANGE.md`](pipes/audit-consumer/OPENFLANGE.md) — Audit consumer pipe manifest (`openflange.org/pipe/v0.1`).
- [`pipes/statement-consumer/OPENFLANGE.md`](pipes/statement-consumer/OPENFLANGE.md) — Statement consumer pipe manifest (`openflange.org/pipe/v0.1`).
