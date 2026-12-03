# OpenFlange v0.1 — contract baseline (orchestrator-owned)

Status: working baseline for all work packages. The orchestrator brief
(`/home/ai/projects/openflange-orchestrator-prompt.html`) is the product
baseline; this file resolves its provisional syntax so that the spec, the Go
implementation, the registry, the websites and DataTug agree. **Only the
orchestrator edits this file.** If you find a defect or need a change, do not
diverge silently: implement the closest conforming behaviour, and report the
proposed change in your handoff. Everything here is `experimental` maturity
unless stated; window framing is `proposed`.

Spec identifiers: `openflange.org/pipe/v0.1`, `openflange.org/pipeline/v0.1`,
`openflange.org/cli/v0.1`, `openflange.org/http/v0.1`,
`openflange.org/registry/v0.1`, plus `openflange.org/lock/v0.1`,
`openflange.org/test/v0.1`, `openflange.org/std/v0.1`.

## 1. Pipe manifest — `OPENFLANGE.md`

UTF-8 Markdown with YAML frontmatter (`---` fences). The frontmatter is the
authoritative contract. The Markdown body MUST contain a visible Markdown
hyperlink whose target is exactly `https://openflange.org/` (links inside HTML
comments, code spans or fenced code blocks do not count). Relative paths
resolve against the manifest's directory and MUST NOT escape the package root
(no `..` traversal out, no absolute paths, no symlink escape).

YAML is parsed safely: YAML 1.2 core schema, no custom tags, duplicate keys
rejected, anchors/aliases rejected (billion-laughs), size limit 1 MiB,
unknown top-level keys rejected unless prefixed `x-`.

```yaml
spec: openflange.org/pipe/v0.1        # REQUIRED
id: mask-email                        # REQUIRED ^[a-z0-9][a-z0-9-]{0,63}$
version: 0.1.0                        # REQUIRED SemVer 2.0
title: Mask email                     # optional
description: ...                      # optional
license: Apache-2.0                   # optional SPDX expression
keywords: [email]                     # optional
maturity: experimental                # proposed|experimental|stable|deprecated
scope: record                         # record|window|dataset (processing scope, default record)
requires: [windows]                   # mandatory features; a runner MUST reject unknown ones
cardinality: one-to-one               # one-to-one | any (default any). one-to-one = exactly one output item per input item, in order
deterministic: true                   # default false. true = same input + parameters always give the same output; no I/O
inputs:  {<port>: Port}               # port name ^[a-zA-Z][a-zA-Z0-9_]{0,63}$
outputs: {<port>: Port}
parameters: {<name>: Parameter}
implementation: Implementation        # REQUIRED
permissions: Permissions              # optional, default none
x-<vendor>-<name>: any                # namespaced extensions
```

**Function-like pipes.** A pipe with exactly one input, exactly one output,
`scope: record`, `cardinality: one-to-one` and `deterministic: true` is
*function-like*: hosts (query languages such as TugQL, spreadsheets, UIs) MAY
call it as a scalar function. `expression` implementations are one-to-one by
construction. For other implementations a runner MUST enforce a declared
`cardinality: one-to-one` at run time (an item that yields zero or several
outputs fails with `E_RUNTIME`). `deterministic` is a declaration the runner
cannot verify in general; hosts that depend on it SHOULD only accept in-process
implementations with no permissions. See RFC 0002.

Kinds by ports: *source* = no inputs, ≥1 outputs; *sink* = ≥1 inputs, no
outputs; otherwise *pipe* needs ≥1 of each. A manifest with neither is invalid.

**Port**
```yaml
kind: records        # records|values|batches|windows|text|binary. Default: `values`
                     # if schema is json-schema with a scalar `type`, else `records`.
required: true       # default true
variadic: false      # inputs only (experimental): accepts a list of producers
description: ...
schema:              # omitted = untyped
  format: json-schema        # json-schema (dialect 2020-12) | arrow | x-<vendor>
  definition: {type: string} # inline, XOR
  path: schema.json          # relative file
mediaTypes: [application/x-ndjson]   # optional; defaults by kind (see §3)
```
For `records`/`values` the schema describes ONE item. For `arrow` format the
definition is the JSON form `{fields: [{name, type, nullable}]}` (type names
per Arrow: `int64`, `float64`, `utf8`, `bool`, `binary`, `decimal128(p,s)`,
`timestamp[us, UTC]`, `date32`).

**Parameter**: `{type: string|integer|number|boolean|array|object, default,
required (default false), description, enum, minimum, maximum}`. Parameters
are immutable for the duration of a node execution.

**Implementation** (discriminated by `type`):

| type | fields | notes |
|---|---|---|
| `builtin` | `name` | runner-provided, e.g. `std:filter`; only used by std/builtin manifests |
| `expression` | `language`, `expression` | per-item. Starlark: each input port's current item is bound to a variable named after the port (single input only in v0.1); `params` is a dict. Result is emitted on the sole output. |
| `script` | `language`, `path`, `entrypoint` (default `process`) | Starlark: `def process(item, params)`; a non-`None` return is emitted on the sole output; `emit(port, value)` writes to any named output; `None` drops. Other languages (`r`, `python`, `node`) are sugar for `executable` with the conventional interpreter (`Rscript --vanilla`, `python3`, `node`). |
| `executable` | `command: [argv...]`, `stdin: <input port>`, `stdout: <output port>`, `env: {K: V}` | CLI protocol §5. `command[0]` relative paths resolve against the manifest. No shell. |
| `http` | `url` (base), `pipe` (remote id, default = `id`) | HTTP Pipe Protocol §6 |
| `pipeline` | `path` | composite; file per §2 |

`wasm` is reserved. Unknown implementation type → reject (`E_UNSUPPORTED`).

**Permissions** (declared by pipe, granted by consumer; enforce or refuse):
```yaml
permissions:
  network: ["api.example.com:443"]   # destinations
  filesystem: {read: ["./data"], write: []}
  subprocess: true
  environment: ["HOME"]
  secrets: ["OPENAI_API_KEY"]
  remoteData: ["api.example.com"]    # record data leaves the machine
```
In-process adapters (builtin, starlark expression/script, pipeline of those)
need no grants. `executable` requires `subprocess`; `http` requires `network`
+ `remoteData` for its host. A runner refuses to run a node whose declared
permissions are not granted (`E_PERMISSION`). Granting is done per node
(`grants:` in pipeline.yaml), or for a whole run via CLI `--grant`/`--trusted`.
`--trusted` (explicit trusted mode) grants everything declared and prints that
restrictions are NOT sandbox-enforced. Composite children cannot exceed the
parent's grants. Subprocesses get a minimal environment (PATH, HOME, LANG,
TMPDIR + declared `environment` + granted secrets); never ambient secrets.

**Package discovery**: a package is a directory. `OPENFLANGE.md` at its root
is the default pipe. Additional pipes live in subdirectories each with their
own `OPENFLANGE.md`. An optional root `openflange.yaml` index
(`spec: openflange.org/package/v0.1`, `default: <path>`, `pipes: [paths]`)
lists them explicitly; npm packages may instead set
`"openflange": {"manifest": "path/OPENFLANGE.md"}` in package.json.

## 2. Pipeline file — `pipeline.yaml`

```yaml
spec: openflange.org/pipeline/v0.1   # REQUIRED when run standalone; MAY be omitted when referenced by a manifest
parameters: {<name>: Parameter}      # standalone only; composite uses the manifest's
nodes:
  <nodeId>:                          # ^[a-z][a-z0-9_-]{0,63}$ ; `inputs`,`outputs`,`params`,`env`,`std`,`builtin` reserved
    pipe: <reference>                # §4
    inputs:
      <port>: {from: <source>}       # or shorthand string; variadic ports: {from: [<source>, ...]}
    outputs:                         # optional per-port consumer-side controls
      <port>: {discard: true}        # explicit discard of a required output
      <port>: {enabled: false}       # disable an optional output
    parameters:
      <name>: <literal> | {$param: name} | {$env: NAME} | {$expr: "<starlark>"}
    grants: Permissions
outputs:
  <name>: {from: <source>}           # pipeline outputs are consumers
layout: ...                          # FORBIDDEN here; layout lives in pipeline.layout.yaml
```
`<source>` grammar: `inputs.<name>` | `<nodeId>.outputs.<port>`.
Consumer-side mappings only; there is no `connections` section and no
producer-side mapping. One producer referenced by N consumers = broadcast (the
producer runs once). One non-variadic input has exactly one producer; multiple
producers require an explicit `std:merge` node.

Standalone pipelines (no manifest) get their external ports by inference:
every `inputs.<name>` referenced is an untyped required `records` input, every
entry of `outputs` an output.

Validation (compile-time, all reported, each with code + location):
`E_REF` unknown node/port/source syntax; `E_DIRECTION` (e.g. `x.inputs.y` as
source); `E_CYCLE`; `E_DUPLICATE`; `E_RESERVED`; `E_UNCONNECTED` (required
input without producer; required output with neither consumer nor discard);
`E_PARAM` (unknown/missing/typed wrongly/out of bounds); `E_SCHEMA`
(demonstrably incompatible schemas or kinds); `E_MEDIA` (no common media type
and no lossless conversion); `E_PERMISSION`; `E_UNSUPPORTED`; `E_MANIFEST`;
`E_PATH` (unsafe path); `E_ATTRIBUTION` (missing openflange.org link);
`E_LOCK`. Uncertain schema compatibility → warning `W_SCHEMA` + optional
runtime validation.

Parameter binding: `$param` = enclosing pipeline/manifest parameter; `$env` =
runner environment configuration (needs `environment` grant); `$expr` = a
Starlark expression over `params` (dict of the enclosing parameters) evaluated
once before the node starts. Secrets are never parameters:
`secrets: {<name>: {$secret: REF}}` resolves from the runner's secret provider
(env by default) and is delivered out of band.

The compiler produces an explicit **execution plan**: nodes, internal edges
(`from` → `to`, media type, inserted conversion if any), enabled ports,
resolved parameters (secrets redacted), adapter + location per node
(`local-go` | `subprocess` | `remote-http`). `openflange validate --plan`
prints it (JSON with `--json`).

Layout/tool state: `pipeline.layout.yaml` next to the pipeline
(`spec: openflange.org/layout/v0.1`, `nodes: {<id>: {x, y}}`), ignored by
runners.

## 3. Streams and execution

Media types and defaults by port kind:

| kind | default media type | item |
|---|---|---|
| records | `application/x-ndjson` (alias `application/jsonl`) | one JSON value (normally object) per line |
| values | `application/x-ndjson` | one JSON scalar per line (a string is a JSON string line: `"a@b.c"`) |
| batches | `application/vnd.apache.arrow.stream` | Arrow IPC record batches |
| windows | `application/x-ndjson; profile="openflange-windows"` | window frames, below |
| text | `text/plain; charset=utf-8` | opaque UTF-8 chunks |
| binary | `application/octet-stream` | opaque bytes |

NDJSON: UTF-8, `\n` terminated lines, final newline REQUIRED on write and
tolerated-missing on read, blank lines are an error (`E_FORMAT`), no BOM.
JSON numbers MUST round-trip losslessly: implementations keep the original
number literal (Go: `json.Number`/raw) so big integers and decimals are
preserved byte-for-byte when passed through.

Conversions: the planner auto-inserts only lossless conversions and lists them
in the plan (`jsonl`↔`x-ndjson` alias; NDJSON records → CSV is NOT automatic;
CSV → NDJSON is explicit via `std:csv-decode`; Arrow↔NDJSON is explicit via
`std:arrow-to-ndjson`/`std:ndjson-to-arrow` and refuses types it cannot
preserve). Parquet is a snapshot format (sink/source), never a live default.

Window framing (**proposed**): on a `windows` port each line is one complete
window: `{"window": {"index": <n>, "partition": <json|null>, "start": <first
item ordinal>, "end": <last item ordinal>, "final": <bool>, "partial":
<bool>}, "items": [...]}`. Empty windows are not emitted for count windows;
end of stream is the stream EOF. Batches are transport units and never imply
window boundaries.

Semantics a runner MUST provide:
- Order is preserved per stream. `std:merge` preserves each input's relative
  order; interleaving unspecified unless `mode: concat` (inputs fully in
  declaration order) is requested.
- Bounded buffers between nodes (default 64 batches × ≤256 items), blocking
  backpressure, no silent drops. Broadcast delivers the same immutable batch to
  every enabled consumer; the slowest consumer bounds the producer.
- Enabled-port set is computed before execution and given to the
  implementation. A disabled/disconnected optional output needs no reader. A
  required output needs a consumer or `discard: true` (the runner drains it).
- Port states: `disconnected`, `connected` (pending), `active`, `completed`,
  `failed`. Empty required streams are valid.
- Run/node states: `pending` → `running` → `completed` | `failed` |
  `cancelled`. First unhandled error fails the run fast: context cancelled,
  every blocked send/receive unblocks, subprocesses are killed (SIGTERM then
  SIGKILL after grace), HTTP sessions DELETEd. Already-emitted output is not
  rolled back; the terminal status is authoritative and reports
  `partialOutput: true`.
- Record-level errors are data: pipes route them on a declared output (e.g.
  `rejected`); nothing is implicit.
- Diagnostics go to the diagnostics channel (stderr for the CLI), never into
  data streams.
- Run report (JSON): `{runId, state, startedAt, durationMs, error:{code,
  message, node}, partialOutput, nodes:{<id>:{state, durationMs,
  ports:{inputs|outputs:{<port>:{state, records, bytes}}}, usage:{...}}},
  conversions:[...]}`. `usage` is free-form adapter-reported (e.g. LLM tokens).
  OpenTelemetry export is optional. No persistent history.

Structured error: `{code: E_*, message, node?, port?, details?}`. Runtime
codes add `E_RUNTIME` (pipe failed), `E_FORMAT`, `E_CANCELLED`, `E_TIMEOUT`,
`E_RESOURCE` (bounded state exceeded), `E_PROTOCOL`.

## 4. References, distributions, lockfile

Reference forms for `pipe:`:
- relative/absolute project path: `./pipes/lowercase` (directory with
  OPENFLANGE.md, or a manifest file path)
- `std:<name>[@<range>]` portable standard library (`std:filter@0.1`)
- `builtin:<runtime>/<name>` runtime-specific (e.g. `builtin:datatug/query`)
- `npm:<pkg>[@range][#<manifest subpath>]`
- `git:<https url>[#<ref>][:<subpath>]`
- `https://host/base/pipes/<id>` remote HTTP pipe (contract discovered live)
- `<publisher>/<name>[@range]` registry reference (resolved through the
  configured registry index to one of the above)
- `pypi:`, `cran:`, `oci:` are *recognised* but v0.1 runners report
  `E_UNSUPPORTED` for installing them (documented capability limit).

`openflange.lock.yaml` (commit it):
```yaml
spec: openflange.org/lock/v0.1
dependencies:
  "<reference exactly as written>":
    resolved: <exact location: path | npm:pkg@1.2.3 | git:url#<commit> | https url>
    version: 0.1.0              # pipe contract version
    revision: <commit sha | npm dist shasum | remote-reported revision | null>
    integrity: sha256-<hex>     # over the manifest + referenced implementation files (sorted path\0content); remote: over the served definition
    dependencies: ["<refs of transitive deps>"]
```
`openflange resolve` creates/completes it; `openflange update [ref]`
re-resolves; `run --locked` fails with `E_LOCK` if any reference is missing or
its integrity differs. Local relative paths are locked by integrity only.
Remote HTTP contract versions do not guarantee an immutable implementation;
the runner records the `revision` the server reports, if any. Fetches are
bounded (size/time), HTTPS only (plain HTTP allowed for loopback), no redirects
to private address ranges (SSRF), npm installs use `--ignore-scripts`.

## 5. CLI protocol (`openflange.org/cli/v0.1`)

Simple pipe: one input on stdin, one output on stdout, stderr = diagnostics,
exit 0 = completed, non-zero = failed. Parameters are passed as env
`OPENFLANGE_PARAM_<UPPER_SNAKE_NAME>` (JSON-encoded unless string) AND in the
config file. Sources read no stdin; sinks write no stdout.

Config: env `OPENFLANGE_CONFIG` = path to a 0600 JSON file (never argv):
```json
{"spec":"openflange.org/cli/v0.1",
 "pipe":{"id":"validate-email","version":"0.1.0"},
 "parameters":{},
 "inputs":{"records":{"enabled":true,"transport":"stdin","mediaType":"application/x-ndjson"},
           "lookup":{"enabled":true,"transport":"http","url":"http://127.0.0.1:41873/inputs/lookup","mediaType":"application/x-ndjson"}},
 "outputs":{"valid":{"enabled":true,"transport":"stdout","mediaType":"application/x-ndjson"},
            "rejected":{"enabled":true,"transport":"http","url":"http://127.0.0.1:41873/outputs/rejected","mediaType":"application/x-ndjson"},
            "stats":{"enabled":false}},
 "token":"<opaque, scoped to this node execution>"}
```
Direction: the **executable GETs additional inputs and POSTs additional
outputs** (`Authorization: Bearer <token>`, streaming bodies; chunked). The
runner owns the endpoint lifecycle: binds 127.0.0.1 on an ephemeral port
before starting the process, accepts exactly one attachment per port (second →
409), returns 401 for a bad token, closes everything at process exit. EOF of
an input = end of GET body; EOF of an output = end of POST body (runner
replies 204). If the process exits 0 without having POSTed an enabled extra
output, that output is an empty completed stream. Cancellation: SIGTERM, then
SIGKILL after 5 s. The token never appears in argv or logs.

Standalone CLI (binary `openflange`): `search <query>`, `inspect <pipe>`,
`validate <pipe|pipeline> [--plan] [--json]`, `resolve`, `update [ref]`,
`run <pipe|pipeline> [--locked] [--input name=path|-] [--output name=path|-]
[--param k=v] [--grant ...] [--trusted] [--report path|-]`, `serve
<pipe|pipeline|dir> [--addr 127.0.0.1:8080] [--token ...]`, `test <pipe|dir>`,
`version`. `run` binds the sole input to stdin and the sole output to stdout by
default. Exit codes: 0 ok, 1 run/test failed, 2 usage/validation error.

## 6. HTTP Pipe Protocol (`openflange.org/http/v0.1`)

```
GET    {base}/pipes                          200 {"spec","pipes":[{"id","version","title","url"}]}
GET    {base}/pipes/{pipeId}                 200 definition JSON (the manifest frontmatter as JSON + "revision")
POST   {base}/pipes/{pipeId}/sessions        201 {"sessionId","sessionToken"?,"expiresAt","urls":{"self","inputs":{port:url},"outputs":{port:url}},"formats":{"inputs":{port:mediaType},"outputs":{port:mediaType}}}
POST   {base}/sessions/{sessionId}/inputs/{port}    streaming request body; 204 at EOF
GET    {base}/sessions/{sessionId}/outputs/{port}   200 streaming response body
GET    {base}/sessions/{sessionId}           200 {"sessionId","state","error"?,"expiresAt","ports":{...counters}}
DELETE {base}/sessions/{sessionId}           204 (cancel + cleanup; idempotent)
```
Session request: `{"version":"0.1.0"|range, "inputs":[ports], "outputs":
[ports], "parameters":{}, "formats":{"inputs":{port:[mediaTypes]},
"outputs":{port:[mediaTypes]}}}`. Canonical URL construction from `{base}` is
normative; the `urls` object is informative convenience.

Status codes: 400 malformed/`E_PARAM`; 401 missing/bad credentials; 404 unknown
pipe/session/port (or port not enabled in session); 406/415 media negotiation;
409 port already attached (one producer per input, one consumer per output; no
reconnect in v0.1) or version not satisfiable; 410 session expired/terminal
and cleaned; 422 required port omitted from session; 429/503 capacity.
Credentials only in `Authorization: Bearer`; never in query strings. If the
server issues no `sessionToken`, the caller's inherited auth applies.

Streaming: inputs and outputs are attached concurrently with independent
requests; a client MUST NOT wait for an input POST response before attaching
outputs; servers MUST start streaming outputs before input EOF when the pipe
produces them. An output response ends normally at EOF. Because status is
committed with the headers, the **authoritative outcome is `GET
/sessions/{id}`** (`state`: `pending|running|completed|failed|cancelled`); a
failed session also aborts open output responses (connection reset / HTTP/2
RST) and SHOULD send trailer `OpenFlange-Status: failed`. Sessions expire at
`expiresAt` only while idle (no attached streams); idle TTL default 60 s
before first attach, and terminal sessions are retained 60 s for status
retrieval, then 410. Server buffers are bounded; a slow reader back-pressures
the pipe. Client disconnect on any attached port cancels the session
(`E_CANCELLED`). TLS is REQUIRED when credentials are sent to non-loopback
hosts; clients refuse otherwise. Responses set `Cache-Control: no-store` and
`X-Accel-Buffering: no`. HTTP/1.1 chunked works; HTTP/2 optional; no
WebSockets.

## 7. Standard library (`std:`, version 0.1)

All record-scope unless noted; default ports `in` → `out` (records).
Expressions are Starlark over `item` (and `params`).

| pipe | parameters / ports |
|---|---|
| `std:map` | `expr` → emits result |
| `std:select` | `fields: [..]` |
| `std:rename` | `mapping: {old: new}` |
| `std:cast` | `fields: {name: string\|integer\|number\|boolean}`; un-castable → fails unless `onError: reject` and output `rejected` connected |
| `std:filter` | `expr`; optional output `rejected` |
| `std:limit` / `std:skip` | `count` |
| `std:distinct` | `fields?`, `maxKeys` (default 1e6, exceed → `E_RESOURCE`) |
| `std:split` | `expr` returning output name; outputs `a`,`b` … declared via `outputs: [names]` param — v0.1: fixed outputs `matched`, `unmatched` with `expr` boolean |
| `std:partition` | `key` expr, `partitions: n`; outputs `p0..p{n-1}` up to 8 (optional ports) |
| `std:merge` | variadic input `in`; `mode: interleave\|concat` |
| `std:batch` / `std:unbatch` | `size`; items become JSON arrays / arrays flattened |
| `std:window` | `size`, `step` (default = size → tumbling; < size → sliding), `partitionBy` expr optional, `emitPartial: true`, `maxPartitions` (default 10000 → `E_RESOURCE`); output kind `windows` |
| `std:window-processing-time` | **draft/proposed**, `durationMs` |
| `std:json-parse` / `std:json-format` | text ↔ records |
| `std:csv-decode` / `std:csv-encode` | `header: true`, `delimiter`; encode requires `fields` or uses first record's keys |
| `std:ndjson-to-arrow` / `std:arrow-to-ndjson` | optional capability (`arrow`); refuse lossy types |
| `std:validate-schema` | `schema`; outputs `valid`, optional `rejected` (items wrapped `{item, errors}`) |
| `std:stdin` / `std:file-source` / `std:http-source` | sources; `path`, `url`; need filesystem/network grants |
| `std:stdout` / `std:file-sink` / `std:discard` | sinks |

Each std pipe ships an OPENFLANGE.md manifest (in the spec repo under
`std/0.1/<name>/`) and portable tests. A runner advertises which std pipes and
capabilities it supports (`openflange version --capabilities`).

## 8. Portable tests (`openflange.org/test/v0.1`)

File `tests/*.test.yaml` (or `openflange.test.yaml`) beside a manifest:
```yaml
spec: openflange.org/test/v0.1
pipe: ..                       # default: the manifest in the parent directory
tests:
  - name: lowercases mixed case
    parameters: {}
    grants: {}                 # or trusted: true
    inputs:
      text: {values: ["Alice@Example.COM"]}   # | {file: in.ndjson} | {text: "..."} | {disconnected: true}
    expect:
      status: completed        # default; or failed/cancelled
      error: {code: E_RUNTIME} # when failed
      outputs:
        text:
          values: ["alice@example.com"]       # | file:
          ordered: true        # default true; false = multiset comparison
          tolerance: 1e-9      # numeric abs tolerance
          count: 1             # optional
          schema: {...}        # JSON Schema every item must satisfy (structural assertions for probabilistic pipes)
          disabled: true       # run with this optional output disconnected
```

## 9. Registry (`openflange.org/registry/v0.1`)

Git repo, authoritative. One file per pipe:
`pipes/<publisher>/<name>.yaml`, where `<publisher>` is a GitHub user/org
login (lowercase) and PR authorship/ownership is verified by CI
(`publishers/<publisher>.yaml` lists GitHub logins allowed to change that
namespace; first PR creating a namespace must come from that login or an org
member — verified via GitHub API in a trusted `pull_request_target`-free
workflow design: untrusted PR job has no secrets and never executes submitted
code).
```yaml
spec: openflange.org/registry/v0.1
publisher: openflange
name: lowercase
title: Lowercase
description: Lower-cases strings
license: Apache-2.0
keywords: [text]
languages: [starlark]          # go|r|javascript|python|starlark|sql|...
runtimes: [starlark]           # adapters needed: starlark|subprocess|node|rscript|http|go|duckdb
mediaTypes: [application/x-ndjson]
distribution: {type: git, url: https://github.com/openflange/openflange-go, path: examples/email/pipes/lowercase}
                               # type: git|npm|http|pypi|cran|oci
deprecated: false              # or {reason, replacedBy}
versions:
  - version: 0.1.0
    manifest: https://raw.githubusercontent.com/.../<commit>/.../OPENFLANGE.md   # immutable URL
    revision: <commit>
    integrity: sha256-<hex>    # of the manifest file bytes
    publishedAt: 2026-12-03
    deprecated: false
```
Publisher file `publishers/<publisher>.yaml`: `{spec, publisher, type:
user|org, owners: [github logins]}`. `versions` are listed ascending (oldest
first); `publishedAt` is optional.

Generated on merge: `index.json` (`{spec, generatedAt, commit?, pipes:[entry + id: "<publisher>/<name>" +
latest: "<version string>"]}`, sorted by id), `index.ndjson` (one entry per line), `facets.json` (distinct languages/runtimes/licences/distribution types/media types/publishers/keywords with counts), static detail pages and a
Pagefind index. Private/federated registries use the same format; the CLI
takes `--registry <url|path>` / `OPENFLANGE_REGISTRY` (default
`https://openflange.com/index.json`, which is NOT live yet — offline/local
path must work).

## 10. Reference fixture: email

`lowercase`: input `text` → output `text`, expression `text.lower()`.
`mask-email`: input `email` → output `email`; parameters `character` (string,
exactly one Unicode code point, default `*`), `preserveFirst`, `preserveLast`
(integers 0..8, default 1). Semantics (operate on Unicode code points):
- Split on the LAST `@`. Valid = exactly one `@`, non-empty local part,
  non-empty domain, no whitespace. Invalid items are NOT masked: they go to
  the optional output `rejected` as `{"value": <input>, "reason": "..."}`; if
  `rejected` is not connected the item fails the run (`E_RUNTIME`) — errors are
  never silently dropped. Non-string input is invalid likewise.
- local length L, keep f=preserveFirst, l=preserveLast. If L > f + l: first f
  chars + (L−f−l) × character + last l chars. If L ≤ f + l (short local part):
  the whole local part is replaced by L × character (never reveal it entirely).
- Domain is preserved unchanged. `Alice@Example.COM` → (lowercase) →
  `alice@example.com` → `a***e@example.com`. `ab@x.io` → `**@x.io`.
  `Ünïcödé@example.com` lowercased `ünïcödé@example.com` → `ü*****é@example.com`.
- Masking is NOT anonymisation (documented in the manifest body).

Composite `normalize-and-mask-email` (input `email`, output `email`) and the
branching variant `normalize-and-mask-email-branching` (outputs `masked` and
`normalized`, both consuming `lowercase.outputs.text`; `mask.outputs.rejected`
is an optional pipeline output).

## Licences
Software, schemas, code examples: Apache-2.0. Specifications and docs:
CC BY 4.0. Registry metadata contributions: CC0-1.0. Trademark clearance is
NOT assumed; brand policy is a draft.

## Amendments (2026-12-03, after the spec lead's handoff)

Where the published specifications under `specs/` resolve a point this baseline
left open, **the specifications are now authoritative**. Accepted changes:

1. Parameters additionally accept `minLength`, `maxLength`, `pattern` (strings;
   lengths in Unicode code points). `mask-email.character` declares
   `minLength: 1, maxLength: 1`.
2. Lock integrity input is length-prefixed: for each file in sorted path order,
   `<path>\0<decimal byte length>\0<content>`.
3. Pipeline `outputs` accept the shorthand string form (`email: mask.outputs.email`).
4. Starlark binding: a non-`None` return is defined only for single-output
   pipes; `emit(port, value)` to a port that is not enabled fails with
   `E_RUNTIME`; `enabled(port)` is available; an expression evaluating to
   `None` emits JSON `null`.
5. `openflange serve` reads its token from `OPENFLANGE_SERVE_TOKEN` (preferred);
   `--token` remains but is documented as visible in the process list.
6. Error-code layering, `requires` feature ids, window ordinals, test-format
   and CLI details: as written in `specs/pipeline/v0.1.md`, `specs/std/v0.1.md`,
   `specs/test/v0.1.md` and `specs/cli/v0.1.md`.
7. Lockfile keys for relative paths are normalised to the project root.

8. **Registry layout (supersedes the paths in §9).** The registry is an
   inGitDB database and an OpenVaultDB publisher:
   `.ingitdb/root-collections.yaml` (collections `pipes`, `publishers`),
   `pipes/.collection/definition.yaml`, `publishers/.collection/definition.yaml`,
   records `pipes/$records/<publisher>~2F<name>.yaml` (key `<publisher>/<name>`,
   `key_encoding: tilde-v1`) and `publishers/$records/<publisher>.yaml`;
   `OVDB.md`, `ovdb.yaml`, `model/openflange-registry.modelspec.{json,hcl}`.
   Validation is two-layer: `ingitdb validate` (CLI ≥ v0.71), then the
   registry's own checks. Record file names must be the canonical tilde-v1
   encoding of the key; date strings are quoted; an `x-` key is accepted only
   when declared in the collection definition. Entry fields, index shape, `id`,
   `latest` and facets are unchanged.
