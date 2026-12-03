---
spec: openflange.org/pipe/v0.1
id: embed
version: 0.1.0
title: Embed
description: Placeholder for an executable that embeds a slice of texts per call.
license: Apache-2.0
batch:
  maxItems: 64
  maxWaitMs: 200
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  vectors: {kind: records}
implementation:
  type: executable
  command: ["./embed"]
permissions:
  subprocess: true
---
# Embed

Batch mode on an `executable`: the manifest is valid. Delivery uses the **proposed** array framing of the CLI specification (section 5.1); a runner that does not implement it reports `E_UNSUPPORTED` and this case counts as skipped. The executable here is a placeholder; this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
