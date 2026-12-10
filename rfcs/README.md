# OpenFlange RFCs

Substantial changes to the OpenFlange specifications go through a public
RFC. The process is deliberately light: OpenFlange is founder-led (see
[GOVERNANCE.md](../GOVERNANCE.md)), and an RFC is the public record of what
was proposed, what was discussed and what was decided.

This process is itself a draft and may change.

## When an RFC is needed

Write an RFC for:

- a new feature, port kind, implementation type, protocol endpoint, wire
  format or error code;
- any change to the observable behaviour of a feature labelled `stable`;
- a change of maturity label (for example `proposed` to `experimental`);
- deprecating or removing a feature.

An RFC is not needed for editorial fixes, clarifications that do not change
behaviour, new examples, or additional conformance fixtures for behaviour
that is already specified. Send those as ordinary pull requests.

## How to submit

1. Copy [`0000-template.md`](0000-template.md) to `rfcs/NNNN-short-title.md`.
   Use `0000` as the number until a maintainer assigns one in the pull
   request.
2. Fill in every section. "Alternatives considered" and "Open questions"
   are not optional.
3. Open a pull request that adds only that file (plus, optionally, draft
   schema or fixture changes that illustrate the proposal).
4. Discussion happens in the pull request. Anyone may comment.
5. The founder (or a maintainer delegated for the affected specification)
   decides and records the decision and its reasons in the RFC's
   `Decision` section. Merging the pull request records the state; it does
   not by itself change any specification.

Machine-readable examples in an RFC should use fenced code blocks tagged
with an `openflange:<kind>` info string so that `tools/validate.py` checks
them against the schemas (see [CONTRIBUTING.md](../CONTRIBUTING.md)).

## States

| State | Meaning |
|---|---|
| `proposed` | Under discussion. May already be described in a specification, labelled `proposed`, so that implementations can try it. |
| `accepted` | The design is agreed. Specification text, schemas and conformance fixtures may be written against it. |
| `experimental` | Specified, with fixtures, and implemented in at least one runner. May still change in a minor version. |
| `stable` | Covered by the compatibility guarantees in [COMPATIBILITY.md](../COMPATIBILITY.md). |
| `rejected` | Declined. The RFC stays in the repository with the reasons. |
| `withdrawn` | Withdrawn by its author. |
| `superseded` | Replaced by a later RFC, which is named in the header. |

## Relation to feature maturity labels

Every feature in the specifications carries one of the maturity labels
`proposed`, `experimental`, `stable` or `deprecated`. The RFC states
`proposed`, `experimental` and `stable` correspond directly to the label
shown on the features the RFC introduces. `deprecated` is applied to a
feature by a later RFC that deprecates it. A feature may appear in a
specification while its RFC is still `proposed`; it is then labelled
`proposed` there, and implementations must not treat it as settled.

## Index

| RFC | Title | State |
|---|---|---|
| [0001](0001-window-framing.md) | Window framing and count windows | proposed |
| [0002](0002-pipes-as-query-functions.md) | Pipes as query-language functions | proposed |
| [0003](0003-batch-mode.md) | Declared batch mode | accepted (experimental implementation) |
| [0004](0004-parallel-and-order.md) | Parallel instances and declared order sensitivity | draft (not implemented) |
| [0005](0005-descriptive-flows-and-semantic-contracts.md) | Descriptive flows and semantic contracts | proposed |
