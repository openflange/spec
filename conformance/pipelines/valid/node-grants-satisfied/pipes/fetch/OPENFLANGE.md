---
spec: openflange.org/pipe/v0.1
id: fetch
version: 0.1.0
inputs:
  in: {kind: records}
outputs:
  out: {kind: records}
implementation:
  type: executable
  command: ["./fetch.sh"]
  stdin: in
  stdout: out
permissions:
  subprocess: true
  network: ["api.example.com:443"]
  remoteData: ["api.example.com"]
  environment: ["LANG"]
  secrets: ["API_TOKEN"]
  filesystem: {read: ["./data"], write: []}
---
# Fetch

Declares every permission category. Placeholder executable: this fixture is validated, not run.

Implements the [OpenFlange](https://openflange.org/) specification.
