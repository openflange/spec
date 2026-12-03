# Decision log

Decisions marked **(unguided)** were made by the orchestrator without explicit founder guidance and are open to reversal.

| # | Date | Decision | Why |
|---|---|---|---|
| D1 | 2026-12-03 | `CONTRACT-BASELINE.md` resolves the brief's provisional syntax and is the single contract for all work packages. **(unguided in detail)** | The brief requires central coordination of schema changes. |
| D2 | 2026-12-03 | Port `kind` defaults to `values` when a JSON Schema has a scalar `type`, else `records`. **(unguided)** | Keeps the brief's lowercase fixture valid without extra keys. |
| D3 | 2026-12-03 | Parameter references use `$param` / `$env` / `$expr`; secrets use `$secret` and are never parameters. **(unguided)** | Unambiguous against literal objects. |
| D4 | 2026-12-03 | Multiple producers need `std:merge`, whose input `in` is `variadic` (experimental). **(unguided)** | Brief demands explicit merge; static ports otherwise. |
| D5 | 2026-12-03 | Invalid emails go to an optional `rejected` output; unrouted invalid items fail the run. **(unguided)** | "Record errors are explicitly routed data; unhandled errors fail fast." |
| D6 | 2026-12-03 | Window framing = one NDJSON line per window with a `window` header object (proposed). **(unguided)** | Simple, testable; RFC 0001 tracks it. |
| D7 | 2026-12-03 | Public repositories under github.com/openflange, pushed as work progresses. | Founder instruction (chat, 2026-12-03). |
| D8 | 2026-12-03 | Deploy the three sites to openflange.org/.dev/.com once they build and pass tests. | Founder instruction (chat, 2026-12-03). |
| D9 | 2026-12-03 | DataTug changes are delivered as draft PRs from wb worktrees, not merged. **(unguided)** | DataTug gates require human SpecScore approval; release is automatic on main. |
| D10 | 2026-12-03 | DataTug's DuckDB materialisations are called "pipeline datasets" to avoid the existing recordset meaning of "dataset". **(unguided)** | Audit risk 1. |
| D11 | 2026-12-03 | Positioning: DataTug is the tool to build pipelines visually and execute them using different databases as sources; OpenFlange stays an independent standard that works without it. | Founder statement (chat, 2026-12-03). Drives DataTug scope: database query sources and the visual designer are the core of M6/M7. |
| D12 | 2026-12-03 | Websites sell the problem first and teach through small scoped examples (email masking as the running example); visual quality targets the best open-standard sites. | Founder instruction (chat, 2026-12-03). |
| D13 | 2026-12-03 | UX and performance are first-class acceptance criteria for the CLI (actionable errors, TTY-aware output, `--json`, benchmarks) and every UI (performance budgets, Lighthouse ≥ 95, accessible interactions), including the DataTug designer. | Founder instruction (chat, 2026-12-03). |
| D14 | 2026-12-03 | OpenFlange pipes are the extension mechanism for TugQL (which has no extension points of its own): function-like pipes as scalar functions first, row-stream stages and sources later. The manifest gains optional `cardinality` and `deterministic`; RFC 0002 specifies the host contract. TugQL grammar, DALgo and OpenVaultDB changes follow as proposals through their own approval gates, after the MVP. | Founder direction (chat, 2026-12-03). TugQL-query-as-source ships in the MVP. |
| D15 | 2026-12-03 | A TugQL pipes MVP is in scope for this MVP: `pipes (` header block and a bar chain after a complete, closed query (CTE body or top-level), with scalar calls as a stretch. Implemented in dal-go/dalgo behind injected interfaces (no OpenFlange import), delivered as a draft PR pending formal approval; OpenVaultDB is not changed. | Founder request (chat, 2026-12-03). |
| D16 | 2026-12-03 | tugql.org is updated to introduce pipes and cross-promote openflange.org (labelled proposed / in development); landed only after openflange.org is live and the syntax is confirmed. | Founder instruction (chat, 2026-12-03). |
| D17 | 2026-12-03 | The OpenFlange registry is an inGitDB database and is published as an OpenVaultDB database listed at directory.openvaultdb.com. Registry layout in baseline §9 changes accordingly once the registry engineer reports the final paths. | Founder instruction (chat, 2026-12-03). |
| D18 | 2026-12-03 | Declared batch mode: `batch: {maxItems, maxWaitMs}` on a pipe; the runner delivers a slice when the maximum is reached, the wait elapses, or the stream ends. No minimum size in v0.1. Boundaries are not semantic. Nodes may only tighten. RFC 0003; implemented now for Starlark and Go builtins, executable/HTTP array framing follows the protocol work. | Founder direction (chat, 2026-12-03). |
