# Test evidence (commands actually run)

| Date | Where | Command | Result |
|---|---|---|---|
| 2026-12-03 | spec | `uv run tools/validate.py` | 385 checks passed, 0 failed |
| 2026-12-03 | openflange-go | `go build ./... && go vet ./... && go test -race ./...` | all 19 packages ok (Go core engineer) |
| 2026-12-03 | openflange-go | `go test ./conformance -count=1` (orchestrator re-run) | ok |
| 2026-12-03 | openflange-go | conformance table | manifests 91/95 (4 skipped), pipelines 76/77 (1 skipped), run tests 235/235 |
| 2026-12-03 | openflange-go | `printf '"Alice@Example.COM"\n' \| openflange run ./examples/email/normalize-and-mask-email` (orchestrator re-run) | `"a***e@example.com"` |
| 2026-12-03 | registry | `pnpm test` with inGitDB CLI | 166/166 |
| 2026-12-03 | registry | `ingitdb validate --path .` (v0.71.1) | 6 records in 2 collections valid |
| 2026-12-03 | tugql-org | `npm test` | 37/37; draft PR datatug/tugql-org#40, CI build green |
