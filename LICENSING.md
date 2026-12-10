# Licensing

This repository contains different kinds of material, licensed separately.
The full licence texts are in [LICENSE-CC-BY](LICENSE-CC-BY) and
[LICENSE-APACHE](LICENSE-APACHE).

## 1. Explanatory documentation and governance: CC BY 4.0

The explanatory documentation and governance prose in this repository are
licensed under the Creative Commons Attribution 4.0 International licence
(CC BY 4.0):

- `*.md` (root documents such as `README.md`, `GOVERNANCE.md`,
  `CONTRIBUTING.md`, `COMPATIBILITY.md`, `CHANGELOG.md`, `BRAND.md` and
  this file);
- `conformance/README.md` and other non-normative explanatory Markdown.

Full text: [LICENSE-CC-BY](LICENSE-CC-BY). SPDX identifier: `CC-BY-4.0`.

## 2. Technical specifications, RFCs, schemas, code and fixtures: Apache License 2.0

Technical specifications, machine-readable artefacts and code are licensed
under the Apache License, Version 2.0 (which includes its standard
copyright and patent grant terms in Section 3):

- `specs/` (all specification documents);
- `rfcs/` (RFCs and the RFC process description);
- `schemas/` (JSON Schema files);
- `tools/` (validation tooling);
- `conformance/` (portable fixtures: manifests, pipelines, run cases,
  scripts and data files);
- `examples/` (example manifests, pipelines and data);
- `std/` (standard library manifests, once supplied);
- `.github/` (CI configuration);
- code snippets and machine-readable examples (YAML, JSON, NDJSON,
  Starlark, R, shell) embedded in documentation so that they can be
  copied directly into software.

Full text: [LICENSE-APACHE](LICENSE-APACHE). SPDX identifier: `Apache-2.0`.

## 3. Not in this repository

Metadata contributed to an OpenFlange registry is intended to be dedicated
under CC0-1.0. That applies to the
[registry repository](https://github.com/openflange/registry), not to this
one. Authors of pipes choose their own licences for their pipes.

## 4. Names and marks

Neither licence above grants any right to use the OpenFlange name or any
logo as a trademark. See [BRAND.md](BRAND.md), which is a DRAFT policy for
review. No trademark clearance has been performed or is asserted.

## 5. The project/ directory

`project/` holds working documents of the project orchestration and is
covered by the documentation terms in 1 unless a file says otherwise.

Where a file carries its own `SPDX-License-Identifier`, that identifier
takes precedence over the directory rules above.
