# Rules for every OpenFlange work-package agent

1. Read first: the brief `/home/ai/projects/openflange-orchestrator-prompt.html`
   (sections relevant to you) and `project/CONTRACT-BASELINE.md` in this repo
   (`/home/ai/projects/github.com/openflange/spec/project/CONTRACT-BASELINE.md`).
   The baseline wins over the brief's "illustrative" syntax. Never edit the
   baseline; report proposed changes in your handoff.
2. Stay inside the repository/directories you own. Do not touch other repos
   except to read them.
3. Repos are LOCAL ONLY. Never `git push`, never create GitHub repos/orgs,
   never publish packages, never deploy, never spend money. No `openflange`
   GitHub org exists yet.
4. Commit your work locally on `main` of your repo in small logical commits
   (conventional-commit style). End every commit message with:
   the `Co-Authored-By:` line for the model the agent runs on (as given in its brief) and
   `Claude-Session: https://claude.ai/code/session_01K8jGCUieWASSz836eVFbgs`
5. Tooling: Go 1.27, Node 22, pnpm 12, python3, uv, jq, curl exist. There is
   no system gcc/docker/R. `source ~/.local/share/openflange-tools/env.sh`
   adds Rscript (with jsonlite), the `duckdb` CLI and a gcc (`$CC`) to PATH.
6. Honesty: never claim a test passed that you did not run. Do not silently
   reduce scope: anything not done goes in your handoff under "Not done" with
   the reason. Mock data must be labelled as such; planned features must be
   labelled planned.
7. Never put secrets in files, args or logs. No paid API calls.
8. Handoff (your final message): what exists (paths), public interfaces
   others depend on, exact verification commands you ran with their real
   results, deviations from/proposed changes to the baseline, not-done list,
   known limitations. Be concise and factual.
