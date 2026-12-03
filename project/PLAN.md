# Plan, dependency graph and status

Legend: ✅ done · 🔄 in progress · ⏳ waiting · ⛔ blocked. Evidence lives in `EVIDENCE.md`.

| # | Work package | Depends on | Owner | Status |
|---|---|---|---|---|
| M0 | Audit | — | orchestrator | ✅ `AUDIT.md` |
| M1 | Specs, schemas, conformance fixtures | baseline | spec lead | ✅ pushed; checker 385/385 |
| M2 | Go core (manifest, compiler, runner, std, lock, tests, CLI) | baseline | Go core | ✅ pushed; race tests green; conformance 235/235 run tests, 5 fixtures skipped pending M3 |
| M3 | Protocols (multi-port CLI endpoints, HTTP server + client) | M2 | protocol engineer | 🔄 |
| M4 | Examples (R, npm, DuckDB, Python HTTP, Go multi-port, LLM/decision) + conformance run | M2, M3, M1 fixtures | examples | 🔄 |
| M5 | Registry tooling + three Astro sites + deployment | baseline | registry / web | 🔄 registry ✅ pushed; sites in progress |
| M6 | DataTug backend (CLI, server API, query source, DuckDB datasets) | M2, M3 | DataTug backend | 🔄 draft PRs |
| M7 | DataTug UI (library, designer, previews, monitor) | M6 API | DataTug frontend | ⏳ |
| M6b | TugQL pipes MVP in dal-go/dalgo (`pipes (` header, bar chain after a closed query, injected catalog + runner); DataTug wires it to the OpenFlange runner | baseline, M2 for wiring | TugQL pipes engineer | 🔄 draft PR, not merged |
| M8 | Verification (e2e demo, security review, regressions) | all | reviewer + orchestrator | ⏳ |
| M9 | Release readiness | M8 | orchestrator | ⏳ |

Dependency graph: baseline → {M1, M2, M5}; M2 → M3 → {M4, M6}; M6 → M7; all → M8 → M9.
