# OpenFlange specification

**Different pipes. One standard.**

OpenFlange is a draft open standard for composable data processing. It
defines how a reusable processing component (a *pipe*) declares its named
input and output ports, schemas, parameters and permissions; how pipes are
connected into *pipelines*; and how pipes are executed locally through
ordinary Unix pipes or remotely over HTTP, regardless of the language or
runtime they are written in.

This repository holds the specifications, their JSON Schemas, the RFCs and
the portable conformance fixtures. It contains no runner; a reference
implementation in Go is being developed separately.

## Status

- **v0.1 draft, experimental.** Every specification here has `version:
  0.1.0-draft` and `status: experimental`. Individual features carry their
  own maturity label (`proposed`, `experimental`, `stable`, `deprecated`).
  Window framing and processing-time windows are `proposed`.
- **Published as drafts, not released.** The repositories are public under
  [github.com/openflange](https://github.com/openflange), and the sites
  [openflange.org](https://openflange.org/) (standard),
  [openflange.dev](https://openflange.dev/) (developers) and
  [openflange.com](https://openflange.com/) (directory) are live. There is
  no tagged release yet; the reference CLI installs from source.
  Schema `$id`s and spec identifiers resolve to pages on openflange.org.
- **No trademark clearance** has been performed for the name. See
  [BRAND.md](BRAND.md) (draft).
- Drafts may change incompatibly; see [COMPATIBILITY.md](COMPATIBILITY.md).

## Specifications

Each specification is versioned independently.

| Specification | Identifier | Document |
|---|---|---|
| Pipe | `openflange.org/pipe/v0.1` | [specs/pipe/v0.1.md](specs/pipe/v0.1.md) |
| Pipeline (incl. stream and execution semantics) | `openflange.org/pipeline/v0.1` | [specs/pipeline/v0.1.md](specs/pipeline/v0.1.md) |
| CLI protocol and standalone CLI | `openflange.org/cli/v0.1` | [specs/cli/v0.1.md](specs/cli/v0.1.md) |
| HTTP Pipe Protocol | `openflange.org/http/v0.1` | [specs/http/v0.1.md](specs/http/v0.1.md) |
| Registry | `openflange.org/registry/v0.1` | [specs/registry/v0.1.md](specs/registry/v0.1.md) |
| Standard library | `openflange.org/std/v0.1` | [specs/std/v0.1.md](specs/std/v0.1.md) |
| Portable tests | `openflange.org/test/v0.1` | [specs/test/v0.1.md](specs/test/v0.1.md) |
| Lockfile | `openflange.org/lock/v0.1` | [specs/lock/v0.1.md](specs/lock/v0.1.md) |
| Package index | `openflange.org/package/v0.1` | [specs/package/v0.1.md](specs/package/v0.1.md) |
| Pipeline layout | `openflange.org/layout/v0.1` | [specs/layout/v0.1.md](specs/layout/v0.1.md) |

Each identifier is also the address at which the document is intended to be
published: `https://openflange.org/<name>/v0.1` (and `…/v0.1.md` as raw
Markdown). **Nothing is published there yet.** Cross-references between the
specifications are written as those absolute URLs; `tools/validate.py`
checks that every such link and anchor resolves to a document and heading in
this repository.

Each document starts with YAML frontmatter (`title`, `spec`, `version`,
`status`, `updated`, `summary`).

## Repository layout

| Path | Contents |
|---|---|
| `specs/<name>/v0.1.md` | The specification documents listed above. |
| `schemas/` | JSON Schema 2020-12 files. Every `$id` is under `https://openflange.org/schemas/`, for example `https://openflange.org/schemas/pipe-v0.1.schema.json`. |
| `conformance/` | Portable fixtures as data: manifests, pipelines and runnable test cases. See [conformance/README.md](conformance/README.md). |
| `examples/` | Transcriptions of the baseline examples, checked against the schemas. |
| `rfcs/` | The RFC process, template and RFCs. See [rfcs/README.md](rfcs/README.md). |
| `std/` | Intentionally empty for now. The manifests of the `std:` pipes will be supplied by the Go reference implementation; until then the normative description of each standard pipe is in the std specification. |
| `tools/validate.py` | Consistency checker for this repository. |
| `project/` | Orchestration working documents (contract baseline, agent rules). |

## A pipe in one screen

A pipe is a directory with an `OPENFLANGE.md`: YAML frontmatter is the
machine-readable contract, the Markdown body is documentation and must
contain a visible link to `https://openflange.org/`.

```markdown openflange:manifest
---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation:
  type: expression
  language: starlark
  expression: text.lower()
---
# Lowercase

Implements the [OpenFlange](https://openflange.org/) specification.
```

Pipes are composed in a `pipeline.yaml` using consumer-side mappings only:

```yaml openflange:pipeline
spec: openflange.org/pipeline/v0.1
nodes:
  lowercase:
    pipe: ./pipes/lowercase
    inputs:
      text: {from: inputs.email}
  mask:
    pipe: ./pipes/mask-email
    inputs:
      email: {from: lowercase.outputs.text}
    parameters:
      character: "*"
      preserveFirst: 1
      preserveLast: 1
outputs:
  email: {from: mask.outputs.email}
```

## Validating this repository

The checker needs only [uv](https://docs.astral.sh/uv/); dependencies are
declared inline in the script and nothing is installed globally.

```sh
uv run tools/validate.py        # all checks
uv run tools/validate.py -v     # list every check
```

It verifies that every schema is a valid JSON Schema 2020-12 document, that
every tagged example in the documents validates against its schema, and
that the conformance fixtures are consistent with the schemas and with
their recorded expectations. It does not execute pipes: the run fixtures
are executed by conformant runners.

## Contributing and governance

OpenFlange is founder-led with public RFCs and pull requests. See
[GOVERNANCE.md](GOVERNANCE.md), [CONTRIBUTING.md](CONTRIBUTING.md) and
[rfcs/README.md](rfcs/README.md). These documents are drafts for review.

## Licence

The material is licensed by kind; see [LICENSING.md](LICENSING.md).

- Explanatory documentation (`*.md`, `conformance/README.md`): CC BY 4.0
  ([LICENSE-CC-BY](LICENSE-CC-BY)).
- Specifications, RFCs, schemas, tools, conformance fixtures, examples and code snippets:
  Apache-2.0 ([LICENSE-APACHE](LICENSE-APACHE)).

Authors of pipes choose their own licences.
