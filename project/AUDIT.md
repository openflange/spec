# M0 audit — 3 December 2026

## Repositories and access
| Repository | Location | State at audit |
|---|---|---|
| openflange/spec, openflange-go, registry, websites | github.com/openflange (org created by the founder on 2026-12-03; public repos created the same day on the founder's instruction) | new |
| datatug/datatug-cli | Go CLI + local server/agent (cobra; `datatug serve`, httprouter, routes under `/datatug/...`) | module go 1.27.3, 100 % statement-coverage gate |
| datatug/datatug-core | engine-free model + project storage (no DB drivers allowed) | 100 % coverage gate |
| datatug/datatug-apps | Nx 24 / Angular 22 zoneless / Ionic 9 / pnpm; changes based on `batch/next-release` | no DAG/canvas library present |
| datatug/backend, datatug-cloud | pin datatug-cli v0.139; not in MVP scope | — |
| datatug/tugql-go | README only; real TugQL parser is `github.com/dal-go/dalgo/tugql` | — |

Cloudflare zones openflange.org / .dev / .com are active in the founder's account.

## Existing DataTug capabilities to reuse
- Query execution: `pkg/secureread` (`Executor.RunNativeSQL`, `RunTugQL`, `StreamFederatedTugQL`), source URLs via `pkg/dbcopy` (duckdb, sqlite, postgres, mysql, sqlserver, …).
- DuckDB already linked (cgo-split files `pkg/dbcopy/duckdb_cgo.go` / `duckdb_nocgo.go`, `dalgo2duckdb`).
- Project storage: `datatug-core/pkg/storage/filestore` (queries, boards, cards, environments, connections, recordsets).
- Out-of-Git cache pattern: `pkg/queryresults` (`~/.datatug/query-results`, refuses roots inside Git, atomic writes).
- UI: results grid `sneat-datatug-results-grid`, CodeMirror editors, `buildAgentUrl` + bearer interceptor for the local agent.
- Not present anywhere: pipelines/DAG concept, Starlark, R, OpenFlange.

## Risks found
1. "dataset" is already a DataTug term (recordsets: `datatug dataset*` commands, `DatasetDef`). DuckDB materialisations need a distinct name (`pipeline datasets`) or a migration.
2. datatug-cli gates: 100 % coverage, SpecScore feature approval with human checkpoints, access-boundary inventory for native openers, hermetic tests, conventional PR titles, release-on-main. DataTug changes therefore land as draft PRs for human approval — not merged autonomously.
3. Build machine has no system gcc/docker/R. A user-level toolchain (conda-forge: gcc, R + jsonlite, duckdb CLI) was installed under `~/.local/share/openflange-tools`; `CGO_ENABLED=0` baseline makes sqlite/duckdb tests fail in datatug-cli (environmental — CI uses cgo).
4. No Angular canvas library is approved; the designer needs one or a hand-rolled SVG canvas.

## Baseline builds/tests (CGO_ENABLED=0, no gcc)
- datatug-core: build, vet, test pass (~64 s).
- datatug-cli: build and vet pass; tests fail only in cgo-dependent packages (go-sqlite3 stub).
