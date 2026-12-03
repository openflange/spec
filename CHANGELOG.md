# Changelog

All notable changes to the OpenFlange specifications, schemas and
conformance fixtures are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each
specification is versioned independently (see
[COMPATIBILITY.md](COMPATIBILITY.md)); entries name the specification they
affect.

Nothing in this repository has been published or released yet. Dates are
the dates of the drafts.

## [Unreleased]

Nothing yet.

## [0.1.0-draft] - 2026-12-03

First complete set of drafts. All contracts are `experimental` unless
stated; window framing and processing-time windows are `proposed`.

### Added

- Specification drafts (`version: 0.1.0-draft`, `status: experimental`):
  - `openflange.org/pipe/v0.1` - `specs/pipe/v0.1.md`: the `OPENFLANGE.md`
    manifest, ports, parameters, implementations, permissions, package
    discovery, the mandatory attribution link.
  - `openflange.org/pipeline/v0.1` - `specs/pipeline/v0.1.md`:
    `pipeline.yaml`, consumer-side mappings, validation and error codes,
    the execution plan, and the stream and execution semantics (media
    types, NDJSON rules, lossless numbers, ordering, backpressure, port and
    run states, failure and partial output, run report).
  - `openflange.org/cli/v0.1` - `specs/cli/v0.1.md`: stdin/stdout
    protocol, execution configuration and loopback HTTP endpoints for
    additional ports, and the standalone `openflange` command set.
  - `openflange.org/http/v0.1` - `specs/http/v0.1.md`: discovery, sessions,
    independent concurrent input and output streams, status codes,
    authoritative session status.
  - `openflange.org/registry/v0.1` - `specs/registry/v0.1.md`: Git-backed
    registry entries, publisher namespaces, generated indexes.
  - `openflange.org/std/v0.1` - `specs/std/v0.1.md`: the portable standard
    library (`std:` pipes).
  - `openflange.org/test/v0.1` - `specs/test/v0.1.md`: portable test files.
  - `openflange.org/lock/v0.1` - `specs/lock/v0.1.md`: `openflange.lock.yaml`.
  - `openflange.org/package/v0.1` - `specs/package/v0.1.md`: packages and
    the `openflange.yaml` index.
  - `openflange.org/layout/v0.1` - `specs/layout/v0.1.md`:
    `pipeline.layout.yaml`.
- Every specification opens with a plain summary, an "At a glance" list,
  a minimal example and a citation rule, and cross-references other
  specifications by absolute `https://openflange.org/<name>/v0.1#anchor`
  URLs (the intended publication addresses; not live).
- Pipe manifest fields `cardinality` (`one-to-one` | `any`) and
  `deterministic`, and the definition of a function-like pipe.
- JSON Schema 2020-12 files under `schemas/`, with `$id`s under
  `https://openflange.org/schemas/`: pipe manifest frontmatter, pipeline,
  layout, lockfile, test file, package index, registry entry, registry
  publisher, registry index, CLI execution configuration, HTTP pipe list,
  pipe definition, session request, session response and session status,
  run report, execution plan, structured error, window frame, registry
  facets.
- Portable conformance fixtures under `conformance/`: valid and invalid
  manifests, valid and invalid pipelines, and runnable cases in the
  portable test format (email fixture, branching, precision passthrough,
  ordering, empty and disconnected ports, failure after output, windows,
  standard pipes).
- RFC process (`rfcs/README.md`), RFC template, and
  [RFC 0001: Window framing and count windows](rfcs/0001-window-framing.md)
  (proposed), and
  [RFC 0002: Pipes as query-language functions](rfcs/0002-pipes-as-query-functions.md)
  (proposed).
- `examples/`: transcriptions of the concrete baseline and brief examples,
  checked against the schemas.
- `tools/validate.py` and a CI workflow that runs it.
- Draft governance, contribution, compatibility and brand documents.
- Licence split: CC BY 4.0 for specifications and documentation,
  Apache-2.0 for schemas, tools, fixtures and code examples.

### Known limitations

- `std/` is empty: the standard library manifests are to be supplied by
  the Go reference implementation.
- The run fixtures have not yet been executed by an OpenFlange runner. They
  are checked statically by `tools/validate.py`; see `conformance/README.md`
  for what was cross-checked and how.
- The registry's on-disk layout (inGitDB) is being finalised and is not yet
  specified; the logical model is.
- Deferred, not specified in v0.1: event-time watermarks, session windows,
  checkpointing and recovery, distributed scheduling, WASM
  implementations, HTTP stream reconnect, dynamic ports.
