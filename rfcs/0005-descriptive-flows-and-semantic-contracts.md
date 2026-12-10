# RFC 0005: Descriptive flows and semantic contracts

- **State:** proposed
- **Author(s):** OpenFlange maintainers
- **Created:** 2026-12-10
- **Affected specifications:** new `openflange.org/flow/v0.1`; additive cross-references from `openflange.org/pipe/v0.1`, `openflange.org/pipeline/v0.1`, `openflange.org/layout/v0.1`, `openflange.org/test/v0.1`
- **Feature maturity requested:** proposed (feature identifier `flow`)
- **Supersedes / superseded by:** none

## Summary

OpenFlange v0.1 defines **executable** component manifests (`openflange.org/pipe/v0.1`) and **executable** DAGs (`openflange.org/pipeline/v0.1`). Many teams, however, need to model, compare, and verify information flows across systems they cannot or will not rewrite as OpenFlange pipes — existing microservices, databases, queues, third-party APIs, physical/hardware interfaces, and human or business processes. This RFC introduces a complementary **descriptive flow and semantic contract specification** (`openflange.org/flow/v0.1`, schema `https://openflange.org/schemas/flow-v0.1.schema.json`). A descriptive flow models systems, ports, directed flows, transformations, structural schemas, MeaningGraph semantic references (`meaning://...`), producer guarantees vs consumer expectations, four epistemic modes (`declared`, `discovered`, `observed`, `proposed`), compatibility findings, change propagation, verification evidence, and visualization projections without changing any existing `pipe/v0.1` or `pipeline/v0.1` contract.

## Motivation

Executable pipelines solve "how do we run portable data components together?". Architecture review, impact analysis, and cross-system assurance face a different problem: **understanding what flows where, what each producer guarantees, what each consumer assumes, and what breaks when something changes.**

Three recurring failure modes motivate this RFC:

1. **Unrewritten systems.** An existing core banking ledger, Kafka topic, PostgreSQL table, hardware terminal, or manual compliance review participates in end-to-end information flow. Requiring every participant to become an executable OpenFlange pipe before modeling its contracts prevents adoption across real brownfield estates.
2. **Structural compatibility is not semantic compatibility.** Two ports can carry identical JSON Schemas (`{amountCents: integer}`) yet represent incompatible domain meanings (a posted settled amount vs an authorization hold) — **same-schema / different-meaning**. Conversely, two ports can carry completely different field layouts (`amountCents` vs `monetaryAmount`) while referring to the same underlying domain concept — **different-schema / same-meaning**.
3. **Silent behavioral assumptions and contract drift.** A producer emits zero-amount authorization verification records; a fee calculator ignores them, while a fraud/dormancy monitor relies on them. Structural schemas say `{amountCents: integer}` in both cases. Filtering out `amountCents == 0` upstream breaks no JSON Schema check, yet silently breaks a downstream business invariant. Teams need explicit producer guarantees vs consumer expectations, alongside separate layers for declared truth, statically discovered assumptions, runtime observed behavior, and proposed changes.

### Separation of concerns

OpenFlange explicitly **MUST NOT** build a universal ontology, domain vocabulary, or requirements specification language inside OpenFlange itself:

- **Information flow topology and port contracts** belong to OpenFlange (`openflange.org/flow/v0.1`).
- **Domain concepts, requirements, and verification evidence** remain external to OpenFlange and MAY be referenced via any supported profile — accepting any valid absolute IRI with an optional `profile` identifier (e.g., **MeaningGraph** `meaning://...` [`profile: meaninggraph`], **SpecsCore** `specscore:` / `https://specscore.org/...` [`profile: specscore`], **schema.org**, **FIBO**, **QUDT**, **AsyncAPI**, **ODCS**, **OpenLineage**, **W3C PROV-DM**, **SysML v2**, or **Rehearse** alongside plain test runners).
- **Payload structure** belongs to existing schema formats (JSON Schema, Arrow, ModelSpec/DataModel, OpenAPI, AsyncAPI, Protobuf, Avro, SQL DDL).

Canonical `openflange://` URI identity for cross-specification links uses `openflange:///{id}` (same repo) or `openflange://{host}/{org}/{repo}/{id}?ref=<pin>` (cross-repo) with typed fragments `#system:<id>`, `#port:<system>.<inputs|outputs>.<port>` (or `#port:<port-id>` when unique flow-scoped port `id` is declared), `#flow:<id>`, `#guarantee:<id>`, and `#expectation:<id>`. Symbolic refs such as `ref: HEAD` MUST NOT be used as pinned baselines or external contract pins.

## Proposal

### 1. Complementary executable vs descriptive flows

| Aspect | Executable pipelines (`openflange.org/pipeline/v0.1`) | Descriptive flows (`openflange.org/flow/v0.1`) |
|---|---|---|
| Primary purpose | Compile and execute portable data pipes | Model, analyze, compare, and verify end-to-end information flows |
| Participants (`nodes` / `systems`) | OpenFlange pipes (`OPENFLANGE.md` manifests) only | Executable pipes/pipelines AND existing services, databases, queues, files, APIs, hardware, human/business processes |
| Execution | Executed by an OpenFlange runner | Descriptive only; never executed directly by a runner (individual `kind: pipe` / `kind: pipeline` systems MAY reference runnable OpenFlange artifacts) |
| Edges | Consumer-side `inputs.<port>.from` only | First-class directed `flows` connecting `from: <system>.outputs.<port>` to `to: <system>.inputs.<port>`, carrying channel, contract, compatibility, and provenance metadata |
| Contracts | Structural `schema` + `mediaTypes` + `kind` | Structural `schema` + MeaningGraph `meanings` + `guarantees` vs `expectations` + `transforms` + `assumptions` |
| Epistemic model | Single declared runnable definition | Four explicit modes: `declared`, `discovered`, `observed`, `proposed` |
| Layout / projection | Forbidden in `pipeline.yaml`; isolated in `pipeline.layout.yaml` | Optional `projection` contract with layout hints (`layoutRef` or inline coordinates), layers, compatibility, change propagation, and verification status |

A descriptive flow file (`*.flow.yaml`) MUST validate against `https://openflange.org/schemas/flow-v0.1.schema.json` and MUST follow the safe YAML rules of `pipe/v0.1 §4.2` (YAML 1.2 core schema, no aliases/anchors/merge keys, no custom tags, no duplicate keys, UTF-8 without BOM, max 1 MiB).

### 2. Systems, ports, and transformations

Each entry in `systems` has a unique system id (`^[a-z][a-z0-9_-]{0,63}$`) and a `kind` from: `pipe`, `pipeline`, `service`, `database`, `queue`, `topic`, `stream`, `file`, `api`, `hardware`, `human`, `process`, `external`.

- When `kind` is `pipe` or `pipeline`, the system SHOULD reference the underlying manifest or pipeline via `pipe:` or `pipeline:`.
- Systems declare `inputs` and `outputs` ports (`flowPort`). A port MAY declare:
  - `id`: optional stable contract identifier (`#port:<id>`, MUST be unique across the flow document whenever supplied; when omitted, canonical external addressing MUST use `#port:<system>.<inputs|outputs>.<port>`);
  - `kind`: `records`, `values`, `batches`, `windows`, `text`, `binary`, `events`, `snapshot`, `physical`, or `human`;
  - `schema`: structural schema reference (`json-schema`, `arrow`, `modelspec`, `openapi`, `asyncapi`, `protobuf`, `avro`, `sql-ddl`, `opaque`, or `x-*`), provided inline (`definition`), by relative file (`path`), or by external component URI (`ref`);
  - `meanings`: list of external semantic references accepting any valid absolute IRI plus an optional `profile` (with `meaning://` registered under `profile: meaninggraph`, optionally qualified by `field`, `role`, and `notes`);
  - `guarantees` (on outputs) and `expectations` (on inputs): structured `contractTerms`.

#### Semantic references (any absolute IRI + optional `profile`)

Port `meanings` separate **what the bytes look like** from **what the data means** without forcing adopters onto one ontology or registry:

- **Profile neutrality:** Any valid absolute IRI (e.g., `meaning://...` [`profile: meaninggraph`], `https://spec.edmcouncil.org/fibo/...` [`profile: fibo`], `http://qudt.org/vocab/...` [`profile: qudt`], `https://schema.org/...` [`profile: schema.org`], or an organization's internal glossary IRI) MUST validate against `flow-v0.1.schema.json`.
- **Different-schema / same-meaning:** Two systems use different structural schemas (e.g., producer emits `{amountCents: integer}` in JSON Schema while consumer reads `{monetaryAmount: {minorUnits: integer, currency: string}}` in ModelSpec/OpenAPI), yet both attach the same semantic IRI (e.g., `meaning://github.com/acme/banking-semantics/transaction-amount`). Compatibility tools MUST NOT reject a structural difference solely because field names differ when an explicit mapping or transform preserves the shared semantic IRI.
- **Same-schema / different-meaning:** Two ports share an identical structural schema (e.g., `{txId: string, accountId: string, amountCents: integer, currency: string}`), yet one carries `posted-transaction` and another carries `authorization-hold`. Connecting them passes structural checks yet MUST be flagged as a **semantic mismatch** (`dimension: semantic`).

#### Transformations (`transforms`)

A system MAY declare `transforms`: declarative descriptions of how input ports map to output ports without embedding executable code. Each transform names `id`, `operation` (`map`, `filter`, `enrich`, `aggregate`, `split`, `merge`, `normalize`, `route`, `emit`, `store`, `side-effect`, `human-action`, `other`), `inputs`, `outputs`, human-readable `summary` / `predicate`, optional `rules` referencing `businessInvariants` (any absolute IRI + optional `profile`), `meanings`, and `contractEffects` (`contractTerms` describing how the transform alters upstream guarantees, e.g., setting `completeness.includeZeroValues: false` on a zero-amount filter).

### 3. Producer guarantees vs consumer expectations

Output ports (`guarantees`), input ports (`expectations`), and flow edges (via `guarantees` and `expectations`) MAY declare contract terms (`$defs/contractTerms`) across eleven orthogonal dimensions. Every dimension and the enclosing `contractTerms` object MAY carry an optional `id` so SpecsCore artifacts and source directives can address specific clauses via `#guarantee:<id>` and `#expectation:<id>`.

**Edge-level `contractTerms` precedence rule (non-overriding):** Edge-level `contractTerms` (`flows[].guarantees`, `flows[].expectations`) are **strictly additive**:
- Edge `guarantees` MUST NOT override or contradict producer port `guarantees` (any conflict is `incompatible`, never silently overwritten), and MUST NOT supply guarantees omitted by the producer port (any guarantee omitted by the producer stays undeclared and MUST flag review rather than silently passing);
- Edge `expectations` apply only to consumer obligations and MUST NOT weaken, relax, or contradict consumer port `expectations` (any conflict or weakening is `incompatible`; they may only add stricter or previously unstated edge obligations).

*(Recommended core vs extensions: implementers targeting minimal conformance should prioritize the core six dimensions — `cardinality`, `completeness`, `units`, `precision`, `meanings`, `businessInvariants` — plus the four epistemic modes; the remaining dimensions act as registered structured extensions as adoption matures.)*

| Dimension | Covers | Closest Standards / Standard Units |
|---|---|---|
| `cardinality` | Multiplicity relation (`exactly-one`, `zero-or-one`, `zero-or-more`, `one-or-more`, `one-to-one`, `zero-or-one-per-input`, `many-to-one`, `any`), `minItems`, `maxItems`, `perInputKey` | JSON Schema `minItems`/`maxItems`; ODCS quality rules |
| `completeness` | Zero-value / null record inclusion (`includeZeroValues`: `true \| false \| required \| excluded \| optional`), `includeNullFields`, `emptyStreamAllowed`, `completeSnapshot`, `requiredFields`, `nullableFields`, `missingRecordPolicy` | ODCS completeness & `required`; Pact consumer matching rules |
| `uniqueness` | `unique`, `keyFields`, `scope` (`global`, `stream`, `window`, `partition`, `batch`), `deduplicated`, `idempotencyKey` | ODCS uniqueness / primary key |
| `ordering` | `ordered`, `scope` (`global`, `partition`, `per-producer`, `window`, `unordered`), `orderBy`, `partitionKey`, `monotonic` | AsyncAPI channel ordering semantics (stream/partition) |
| `timing` | `deliveryModel` (`streaming`, `micro-batch`, `scheduled-batch`, `request-response`, `event-driven`, `manual`, `batch`), `maxLatencyMs`, `slaLatencyMs`, `schedule`, `timeoutMs` | AsyncAPI bindings; ODCS SLA latency |
| `freshness` | `maxAgeMs`, `maxAge`, `timeBasis` (`event-time`, `processing-time`, `ingestion-time`, `wall-clock`), `watermarkLagMs` | ODCS SLA freshness; OpenLineage run/dataset timing |
| `units` | Per-field or port unit declarations (`unit`, `system`, `currencyField`, `scaleFactor`; prefer UCUM/QUDT unit IRIs & ISO 4217 currency codes) | **QUDT** / **UCUM** unit IRIs; **ISO 4217** currency codes |
| `precision` | `numericRepresentation` (`exact-decimal`, `integer-minor-units`, `ieee754-float`, `arbitrary-precision`, `unspecified`), `decimalPlaces`, `roundingMode` | SQL DDL `NUMERIC(p,s)`; IEEE 754; QUDT/ODCS types |
| `errorSemantics` | `mode` (`dead-letter-port`, `fail-fast`, `skip-and-log`, `retry-then-dlq`, `compensating-event`, `best-effort`, `manual-escalation`), `errorPort`, `retryable`, `idempotent`, `maxRetries` | AsyncAPI dead-letter / reply channels; Pact error contracts |
| `operationalConstraints` | `maxThroughputRps`, `maxPayloadBytes`, `rateLimit`, `availabilitySlo`, `retention`, `classification` (`public`, `internal`, `confidential`, `pii`, `regulated`) | ODCS SLA / security classification; OpenAPI rate headers |
| `businessInvariants` | External requirement/invariant references (any valid absolute IRI + optional `profile`, with `specscore:` / `https://specscore.org/...` registered as `specscore` profile; optional `id`, `description`, `severity`) | SpecsCore (`specscore:`); SysML v2 requirements; ODCS business rules |

### 4. Four epistemic flow modes and comparison rules

Every `openflange.org/flow/v0.1` document MUST declare `mode`:

- **`declared`** — Explicitly authored and accepted specification of intended topology, schemas, meanings, guarantees, and expectations.
- **`discovered`** — Inferred from static analysis, code-intelligence graphs (such as CodeGrapher), schema extraction, or configuration mining. Discovered flows, edges, and `assumptions` MUST carry `provenance` (including `tool`, `commit`/`revision`, `confidence`), and MUST remain distinct from `declared` contracts.
- **`observed`** — Measured from runtime telemetry, traces, OpenLineage run events, OpenFlange run reports, or stream sampling. Captures observed rates, null/zero-value presence, latencies, and actual payload shapes at a specific `capturedAt` / deployment.
- **`proposed`** — A candidate flow change (such as adding a filter transform in a branch or PR) referencing a `baseline` flow for pre-merge compatibility and change-propagation analysis.

#### Normative comparison rules

1. **Strict epistemic separation.** Tooling MUST NOT silently promote `discovered` inferences or `observed` telemetry into `declared` truth. Unverified `discovered` assumptions MUST be surfaced as `status: unverified` until reviewed and explicitly accepted into a `declared` document.
2. **Producer guarantee vs consumer expectation check.** For every edge (`from` producer output -> `to` consumer input) and every declared dimension:
   - **`compatible`:** Every consumer expectation is satisfied by an equal or stronger producer guarantee (for example, producer guarantees `includeZeroValues: true` and consumer sets `includeZeroValues: true` or `optional`; or producer guarantees `ordered: true, scope: global` and consumer expects `ordered: true, scope: partition`).
   - **`incompatible`:** A producer guarantee contradicts or is weaker than a consumer expectation (for example, producer sets `includeZeroValues: false` while consumer expects `includeZeroValues: true`; or producer uses `ieee754-float` precision while consumer requires `integer-minor-units`; or `meanings` conflict on the same structural schema). Tooling MUST emit a structured `compatibilityFinding` naming `flowId`, `dimension`, `producer`, `consumer`, `guaranteeRef`, `expectationRef`, and any impacted `specRef`.
   - **`uncertain`:** One side omits a guarantee/expectation that the other side constrains, or uses an unrecognized schema format without semantic disambiguation.
3. **Cross-mode comparison:**
   - `declared` vs `discovered`: reports undocumented flows, unreferenced ports, and unverified implicit assumptions (`assumptions`).
   - `declared` vs `observed`: reports runtime `drift` (for example, zero-amount records stopped appearing in production even though `declared` says `includeZeroValues: true`, or observed p99 latency exceeds `slaLatencyMs`).
   - `proposed` vs `declared` (and `observed`): computes `changePropagation`, reporting impact coverage across known downstream flows, ports, consumer expectations, requirement references, and verification scenarios while explicitly surfacing unresolved or unmodeled boundaries (`uncertain`). Any proposed change that **weakens or removes a consumer expectation**, **drops a producer guarantee**, or **drops a `businessInvariants`, `specRef`, or `meaning` reference** MUST yield `requiresHumanApproval` (never silently clean) — applying equally to human-authored and AI-proposed diffs.

### 5. Visualization projection contract

The optional `projection` section (and the enclosing `flow-v0.1` model) defines a machine-readable contract for visualization and assurance UIs without polluting executable `pipeline.yaml` files:

- **Topology & optional layout hints:** `projection.systems` (`{x, y, width, height, group, collapsed}`), `projection.groups` (logical boundaries such as bounded contexts or infrastructure tiers), `projection.routes` (`waypoints`, `highlight`), and optional `projection.layoutRef` pointing to a sidecar layout file (`openflange.org/layout/v0.1`).
- **Contract & semantic overlays:** `projection.layers` enables toggling `topology`, `contracts` (guarantees & expectations), `meanings` (`meaning://` semantic badges), `discovered-assumptions`, `compatibility` (findings), `change-propagation`, and `verification` (Rehearse / OpenFlange test evidence).
- **Evidence freshness:** Every `verification` item (`rehearse-scenario`, `openflange-test`, `contract-check`, `runtime-probe`) carries `status` (`passed`, `failed`, `inconclusive`, `stale`, `unverified`), `commit`, and `runAt` so viewers never confuse stale test evidence with current verification.

### 6. Machine-checked flow example

The following minimal `openflange:flow` document illustrates a `declared` descriptive flow with mixed system kinds (an existing service, an OpenFlange pipe, and a human review step), structural schemas, MeaningGraph semantic references, producer guarantees, and consumer expectations:

```yaml openflange:flow
spec: openflange.org/flow/v0.1
id: ledger-audit-minimal
version: 0.1.0
maturity: proposed
mode: declared
systems:
  core-ledger:
    title: Core Banking Ledger
    kind: service
    outputs:
      transactions:
        kind: records
        schema:
          format: json-schema
          definition:
            type: object
            required: [txId, accountId, amountCents, currency]
            properties:
              txId: {type: string}
              accountId: {type: string}
              amountCents: {type: integer}
              currency: {type: string}
        meanings:
          - ref: meaning://github.com/acme/banking-semantics/posted-transaction
          - ref: meaning://github.com/acme/banking-semantics/transaction-amount
            field: amountCents
        guarantees:
          id: ledger-feed-guarantees
          completeness:
            id: zero-included
            includeZeroValues: true
            notes: Zero-amount verification entries are emitted verbatim.
          units:
            fields:
              amountCents: {unit: minor-currency-unit, currencyField: currency}
          precision:
            numericRepresentation: integer-minor-units
            decimalPlaces: 0
          businessInvariants:
            - ref: specscore://github.com/acme/banking-specs/spec/features/ledger-feed#req:emit-zero-amount-checks
  zero-auditor:
    title: Card Verification Auditor
    kind: pipe
    pipe: ./pipes/audit-consumer/OPENFLANGE.md
    inputs:
      transactions:
        kind: records
        meanings:
          - ref: meaning://github.com/acme/banking-semantics/posted-transaction
        expectations:
          id: auditor-expectations
          completeness:
            id: require-zero-values
            includeZeroValues: true
          businessInvariants:
            - ref: specscore://github.com/acme/banking-specs/spec/features/card-verification-audit#req:zero-amount-probe-detection
    outputs:
      alerts:
        kind: records
  compliance-desk:
    title: Fraud Compliance Review
    kind: human
    inputs:
      alerts:
        kind: human
flows:
  - id: ledger-to-auditor
    from: core-ledger.outputs.transactions
    to: zero-auditor.inputs.transactions
    channel: kafka
    compatibility:
      status: compatible
  - id: auditor-to-compliance
    from: zero-auditor.outputs.alerts
    to: compliance-desk.inputs.alerts
    channel: manual-handoff
```

Invalid flows (for instance, missing `mode` or using an unsupported `kind`) are rejected by the schema:

```yaml openflange:flow invalid
spec: openflange.org/flow/v0.1
id: missing-mode
systems:
  core-ledger:
    kind: service
flows:
  - id: self-edge
    from: core-ledger.outputs.out
    to: core-ledger.inputs.in
```

### 7. Existing standards review: reuse vs gaps

OpenFlange `flow/v0.1` deliberately reuses established formats for what they do best and fills only the cross-system flow and guarantee-vs-expectation gap:

| Standard | Exact reuse / interop in OpenFlange | Gaps relative to this RFC |
|---|---|---|
| **SysML v2** | Conceptually aligns with port-flow separation, system boundaries, and requirement linkage (`specscore:` instead of SysML requirements). | Heavyweight MBSE/KerML metamodel and tooling stack; lacks Git-native lightweight YAML contracts for software streams, epistemic `discovered`/`observed`/`proposed` comparison, and OpenFlange pipe binding. |
| **OpenAPI** | Referenced directly via `schema: {format: openapi, ref: "..."}` for HTTP/REST request and response payloads. | Endpoint- and request/response-centric; does not model multi-hop streaming/batch topologies, non-HTTP participants (databases, hardware, human processes), consumer expectations, or cross-system change propagation. |
| **AsyncAPI** | Referenced directly via `schema: {format: asyncapi, ref: "..."}` for event-driven broker channels and message payloads. | Focused on message broker pub/sub contracts; lacks first-class consumer-side expectation vs producer-guarantee compatibility diagnostics, semantic disambiguation (`meaning://`), and `discovered`/`observed`/`proposed` modes. |
| **JSON Schema** | Reused directly (`json-schema` 2020-12) for item-level payload structure on ports. | Structural only; cannot distinguish same-schema / different-meaning payloads or express stream ordering, freshness SLAs, zero-value completeness policies, or cross-hop invariants. |
| **RDF / OWL** | None directly in `flow/v0.1` (semantic identity is delegated to MeaningGraph `meaning://` URIs, which remain external to OpenFlange). | Open-world reasoning semantics conflict with closed-world CI contract checks; steep operational complexity compared to Git-backed YAML + JSON Schema. |
| **SHACL** | Conceptually analogous to constraint validation on data shapes. | Designed for validating RDF graphs, not heterogeneous operational data streams, producer/consumer compatibility matrices, or runtime latency/freshness drift. |
| **OpenLineage** | Direct interop source for both design-time (`JobEvent` / `DatasetEvent`) and runtime (`RunEvent`) lineage edges and facets into `declared` / `observed` flow evidence. | Focuses on event emission rather than pre-change assume-guarantee (`expectations` vs `guarantees`) compatibility diagnostics and multi-mode semantic diffs. |
| **W3C PROV** | Informs the format-independent Entity/Activity/Agent `provenance` model (`source`, `tool`, `method`, `commit`, `capturedAt`) used in `discovered` and `observed` modes. | Abstract provenance ontology (`Entity`/`Activity`/`Agent`); lacks concrete operational port contracts, schema bindings, and compatibility rules. |
| **BPMN** | Descriptive flows can represent human/business activities (`kind: human`, `kind: process`) as information-producing/consuming nodes without adopting BPMN XML. | Control-flow orchestration notation (gateways, loops, swimlanes); weak on typed data contracts, semantic references, and guarantee/expectation verification (and OpenFlange reserves `workflow` for separate future control-flow work). |
| **ODCS (Open Data Contract Standard)** | Strong alignment on dataset SLA/quality/unit/operational metadata; OpenFlange `guarantees` can reference or ingest ODCS dataset contracts on `database` / `file` systems. | Single-dataset producer contract; does not model end-to-end multi-hop topologies, consumer-side expectations, semantic IRI unification across heterogeneous schemas, or 4-mode epistemic comparison. |
| **Pact (Consumer-Driven Contracts & `can-i-deploy`)** | Direct intellectual peer for matching consumer expectations against producer capabilities prior to deployment. | Focuses on HTTP/message request-response consumer interaction verification between paired APIs rather than multi-hop dataflows (`transforms.contractEffects`), non-HTTP systems (hardware/human processes), or domain meaning preservation across schema transforms. |
| **Contract-Based Systems Engineering (CBSE / Assume-Guarantee)** | Supplies the foundational assume-guarantee (`A/G`) theory behind `expectations` (assumptions on inputs) paired with `guarantees` (promises on outputs) and compositional impact propagation. | Typically formalized in domain-specific academic tools/logics (e.g., temporal logic over cyber-physical models) rather than lightweight Git-native YAML paired with JSON Schema, external semantic profiles, and Rehearse. |

## Compatibility

This proposal is **100% additive and non-breaking**:

- Existing `openflange.org/pipe/v0.1` manifests and `openflange.org/pipeline/v0.1` files are unchanged and remain completely valid without any new fields.
- Executable runners ignore `*.flow.yaml` files and do not require `requires: [flow]` on existing pipes.
- A pipe manifest MAY optionally add `x-*` metadata if an author wishes to hint MeaningGraph concepts inside `OPENFLANGE.md` before any future `pipe/v0.2` promotes semantic fields, or keep `OPENFLANGE.md` purely structural while binding semantic contracts in `*.flow.yaml`.
- Tools that do not implement `openflange.org/flow/v0.1` report `E_UNSUPPORTED` when explicitly asked to process a document whose `spec` is `openflange.org/flow/v0.1`.

## Security considerations

- **Safe YAML:** `*.flow.yaml` documents are untrusted input and MUST follow `pipe/v0.1 §4.2` (1 MiB size limit, YAML 1.2 core schema, no aliases/anchors/merge keys, no custom tags, duplicate keys rejected).
- **No implicit network fetches:** `meaning://` and `specscore:` URIs in a flow document MUST NOT trigger implicit network requests during offline validation. Pinning and offline checkout rules follow SpecsCore's explicit-network and pin-agreement model.
- **No secrets or record payloads:** Descriptive flow files and visualization projections MUST NOT contain credentials, tokens, or raw production record samples (schema and contract summaries only; operational constraints MAY note PII/regulated data classifications without exposing sensitive values).
- **Epistemic integrity:** Untrusted `discovered` or `observed` reports MUST carry provenance and MUST NOT auto-promote into `declared` contracts or silently pass verification gates.

## Conformance

Portable conformance fixtures demonstrating this RFC (when promoted toward `experimental`) will live under:

- `conformance/flows/valid/`: declared flow with mixed `pipe`/`service`/`human` systems; `proposed` flow compatible with downstream expectations; semantic equivalence (`different-schema / same-meaning`).
- `conformance/flows/invalid/`: schema violations (`missing-mode`, unsafe YAML); semantic mismatch (`same-schema / different-meaning`); incompatible `completeness.includeZeroValues` (`producer: false` vs `consumer: true`); incompatible `precision` / `units`.
- Illustrative working examples already accompany this RFC in `examples/banking-transaction-feed/`.

## Alternatives considered

- **Do nothing (use `pipeline.yaml` only).** Fails for brownfield services, databases, hardware, and human processes that cannot be wrapped as executable OpenFlange pipes, and conflates execution wiring with cross-system contract analysis.
- **Embed descriptive contracts and layout coordinates directly into `pipeline.yaml`.** Breaks `pipeline/v0.1`'s deliberate minimal execution boundary (`pipeline/v0.1 §3.1` forbids `layout` and `connections`) and forces every analyzed system to pretend it is runnable.
- **Build an OpenFlange-native domain ontology inside `schemas/`.** Duplicates MeaningGraph and SpecsCore, coupling data-flow tooling to domain vocabulary and business-rule authoring.
- **Adopt ODCS or OpenLineage verbatim as the flow format.** Neither captures multi-hop consumer expectations, 4-mode epistemic comparison (`declared`/`discovered`/`observed`/`proposed`), or `same-schema / different-meaning` semantic disambiguation.

## Open questions

1. Should a future `pipe/v0.2` or `pipe/v0.1` amendment promote `meanings` and `guarantees` directly onto `OPENFLANGE.md` ports (without `x-` prefixes), or keep them strictly in `*.flow.yaml` and optional `x-` extensions?
2. Which compatibility dimensions (`completeness`, `precision`, `units`, `ordering`) should be required vs optional for static error (`E_CONTRACT`) vs warning (`W_CONTRACT`) classification in a reference flow analyzer?
3. How should `observed` telemetry adapters (such as OpenLineage or OpenFlange `run-report` ingestion) serialize sampled distributions (e.g., observed null/zero-value ratios) without leaking record data?

## Deferred

- Executable verification or runtime enforcement of descriptive `service`/`human`/`hardware` contracts by `openflange run` (execution remains scoped to `pipe/v0.1` and `pipeline/v0.1`).
- Automated `discovered` extractors for specific languages/frameworks (owned by static analysis providers such as CodeGrapher).
- Control-flow orchestration constructs (branches, loops, retries, schedules — still reserved under `workflow`).

## Decision

Proposed — under discussion. Nothing in the v0.1 executable specifications (`pipe/v0.1`, `pipeline/v0.1`, `cli/v0.1`, `http/v0.1`, `std/v0.1`, `test/v0.1`, `lock/v0.1`, `package/v0.1`, `registry/v0.1`, `layout/v0.1`) changes until this RFC is accepted.
