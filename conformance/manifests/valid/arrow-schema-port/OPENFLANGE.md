---
spec: openflange.org/pipe/v0.1
id: sum-amounts
version: 0.1.0
scope: dataset
requires: [arrow]
inputs:
  batches:
    kind: batches
    schema:
      format: arrow
      definition:
        fields:
          - {name: id, type: int64, nullable: false}
          - {name: amount, type: "decimal128(18,2)", nullable: true}
          - {name: at, type: "timestamp[us, UTC]"}
          - {name: day, type: date32}
          - {name: label, type: utf8}
          - {name: ok, type: bool}
          - {name: blob, type: binary}
          - {name: ratio, type: float64}
outputs:
  totals:
    kind: batches
    mediaTypes: [application/vnd.apache.arrow.stream]
    schema:
      format: arrow
      definition:
        fields:
          - {name: total, type: "decimal128(38,2)", nullable: false}
implementation:
  type: executable
  command: ["./sum-amounts"]
  stdin: batches
  stdout: totals
permissions:
  subprocess: true
---
# Sum amounts

Arrow-typed `batches` ports using the JSON form of an Arrow schema. The executable is a placeholder; this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
