# Brand and trademark policy

> **DRAFT FOR REVIEW - NOT IN EFFECT.**
> This document is a proposal. It has not been reviewed by legal counsel.
> **No trademark search or clearance has been performed** for the name
> "OpenFlange", the phrase "Different pipes. One standard." or any logo,
> in any jurisdiction. Nothing here asserts that any of them is a
> registered or unregistered trademark, that they are available for use,
> or that they do not conflict with the rights of others. The name may
> have to change. Do not rely on this document for legal decisions.

## Purpose

If and when the project's names and marks are cleared and adopted, this
policy is meant to let people talk about, implement and build on the
standard freely, while preventing uses that would mislead others about
what is official, endorsed or conformant.

In this draft, "the marks" means the name OpenFlange and any logo the
project may adopt later. No logo exists at the time of writing.

## What the licences do and do not cover

The specifications are licensed under CC BY 4.0 and the schemas, tools and
fixtures under Apache-2.0 (see [LICENSING.md](LICENSING.md)). Those licences cover
copyright. Neither grants any right in the marks.

## Intended permitted uses (no permission needed)

The intent is to permit nominative, truthful reference, such as:

- stating that software "implements the OpenFlange Pipe specification
  v0.1" or "is compatible with OpenFlange", when that is accurate;
- referring to the specifications, schemas and fixtures by name in
  documentation, articles, talks, courses and books;
- describing a pipe, package, adapter or service as "an OpenFlange pipe"
  or "for OpenFlange";
- linking to the project's sites.

## The attribution link in manifests

The Pipe specification requires the Markdown body of every `OPENFLANGE.md`
manifest to contain a visible hyperlink to `https://openflange.org/`.

That link is an **attribution**: it identifies the standard the manifest
is written against so that a reader can find its definition. It is **not
an endorsement**. Its presence does not mean that the project has
reviewed, tested, approved, certified or is otherwise associated with the
pipe, its author or its publisher. Authors must not present it as such,
and no permission is needed to include it.

## Intended restricted uses (would need permission)

- Using the marks, or confusingly similar names, as the name of a product,
  company, organisation, domain or package namespace in a way that suggests
  it is the official project (for example "OpenFlange Pro", "OpenFlange
  Cloud", "Official OpenFlange Registry").
- Suggesting endorsement, sponsorship, certification or partnership that
  does not exist.
- Using the marks for a modified version of the specifications. The
  licences allow forks; a fork that changes normative behaviour should use
  a different name and say that it is derived from OpenFlange.
- Altering a logo, once one exists.

Descriptive names that put another name first and use the mark only to
describe compatibility (for example "Acme Runner for OpenFlange") are
intended to be acceptable.

## Conformance claims

There is no certification programme, and the project does not verify
claims. Conformance is self-assessed against the portable fixtures in
`conformance/`. The intended wording rules are:

- **Be specific.** Name the specification, its version and what was
  tested, for example: "Passes the OpenFlange v0.1 conformance fixtures
  for manifests, pipelines and runs (conformance suite at commit
  `abc1234`), except the window fixtures."
- **Be honest about scope.** State the fixture groups that were skipped or
  failed, and the optional capabilities that are not implemented.
- **Do not say** "certified", "officially compliant", "approved" or
  similar words that imply review by the project.
- **Drafts are drafts.** While a specification is a `0.x` draft, claims
  should say "draft" (for example "implements the OpenFlange Pipeline v0.1
  draft"), because the contract may change.
- A claim about a feature labelled `proposed` should say that the feature
  is proposed.

A claim that is false or misleading would be treated as a misuse of the
marks under the eventual policy.

## Registries and directories

The registry format is open, and private or federated registries are
expected. Operating a registry that uses the format does not require
permission. It should not be presented as the project's own public
directory.

## Open points for review

- Clearance and, if appropriate, registration of the name; which entity
  would hold the marks.
- Whether a logo is adopted, and its usage rules.
- Whether a conformance mark or badge is wanted, and how claims would be
  verified.
- How permission requests are made and answered (no contact address exists
  yet).
- Interaction with package-registry naming rules (npm, PyPI, CRAN, OCI).

Until this policy is reviewed and adopted, treat it as a statement of
intent only.
