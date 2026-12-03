# RFC NNNN: Title

- **State:** proposed
- **Author(s):** name (GitHub login)
- **Created:** YYYY-MM-DD
- **Affected specifications:** e.g. `openflange.org/pipeline/v0.1`
- **Feature maturity requested:** proposed | experimental | stable | deprecated
- **Supersedes / superseded by:** none

## Summary

One paragraph: what changes and why.

## Motivation

The problem being solved, who has it, and why the current specifications
are insufficient. Link issues or prior discussion.

## Proposal

The design, precise enough to implement. Use RFC 2119 keywords (MUST,
SHOULD, MAY) for normative statements. Include:

- document or wire format changes (with tagged, schema-checked examples);
- behaviour of runners, pipes, clients and servers;
- new or changed error codes;
- schema changes (`schemas/`).

## Compatibility

Effect on existing manifests, pipelines, lockfiles, protocols and runners.
State whether the feature must be listed in `requires`, and what a runner
that does not implement it does (normally `E_UNSUPPORTED`).

## Security considerations

New permissions, new data flows, resource bounds, or "none" with a reason.

## Conformance

Which portable fixtures under `conformance/` would demonstrate the
behaviour. A proposal cannot become `experimental` without fixtures.

## Alternatives considered

Other designs and why they were not chosen, including "do nothing".

## Open questions

What is not yet decided.

## Deferred

Related work that is explicitly out of scope.

## Decision

Filled in by the maintainers: decision, date, reasons.
