#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema>=4.21", "pyyaml>=6", "rfc3339-validator>=0.1.4"]
# ///
# SPDX-License-Identifier: Apache-2.0
"""Consistency checker for the OpenFlange specification repository.

Run from anywhere:

    uv run tools/validate.py            # all checks
    uv run tools/validate.py -v         # list every check

What it checks (see conformance/README.md for the fixture layout):

 1. every file in schemas/ is a valid JSON Schema 2020-12 document with an
    $id under https://openflange.org/schemas/ and resolvable $refs;
 2. every fenced example in specs/, rfcs/ and the root docs whose info string
    carries an `openflange:<kind>` marker validates against the schema for
    that kind (or fails it when marked `invalid`);
 3. the concrete JSON examples of project/CONTRACT-BASELINE.md and the
    transcribed baseline examples listed in examples/index.yaml;
 4. conformance/manifests: valid cases parse, validate and pass the semantic
    checks implemented here; invalid cases fail at the stage and with the
    codes recorded in expect.yaml;
 5. conformance/pipelines: the same, using a small structural pipeline
    checker (references, direction, cycles, connectivity, parameters,
    demonstrable schema incompatibility, grants);
 6. conformance/runs: every *.test.yaml validates against the test schema,
    its target resolves, referenced files exist and port names are declared;
 7. when the sibling ../registry repository exists: its entries, publisher
    files and generated index/facets validate against the registry schemas.

This tool is NOT a runner: it never executes a pipe. Run fixtures are
executed by conformant runners (see conformance/README.md).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_BASE = "https://openflange.org/schemas/"
MAX_YAML_BYTES = 1 << 20

# ----------------------------------------------------------------------------
# Safe YAML: YAML 1.2 core schema, no anchors/aliases, no custom tags,
# duplicate keys rejected, single document, 1 MiB limit.
# ----------------------------------------------------------------------------


class DocError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


class _Loader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise DocError("E_MANIFEST", "YAML aliases are not allowed")
        event = self.peek_event()
        if getattr(event, "anchor", None):
            raise DocError("E_MANIFEST", "YAML anchors are not allowed")
        tag = getattr(event, "tag", None)
        if tag and not (isinstance(event, yaml.ScalarEvent) and event.implicit[0]) and tag not in ("!",):
            if not getattr(event, "implicit", True) or isinstance(event, yaml.ScalarEvent):
                raise DocError("E_MANIFEST", f"explicit YAML tag {tag!r} is not allowed")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                raise DocError("E_MANIFEST", "YAML merge keys are not allowed")
            key = self.construct_object(key_node, deep=True)
            try:
                dup = key in seen
            except TypeError:
                raise DocError("E_MANIFEST", "mapping keys must be scalars")
            if dup:
                raise DocError("E_DUPLICATE", f"duplicate key {key!r} at line {key_node.start_mark.line + 1}")
            seen.add(key)
        return super().construct_mapping(node, deep)


# Replace PyYAML's YAML 1.1 implicit resolvers by the YAML 1.2 core schema.
_Loader.yaml_implicit_resolvers = {}
for _tag, _rx, _first in [
    ("tag:yaml.org,2002:null", r"^(?:~|null|Null|NULL|)$", ["~", "n", "N", ""]),
    ("tag:yaml.org,2002:bool", r"^(?:true|True|TRUE|false|False|FALSE)$", list("tTfF")),
    ("tag:yaml.org,2002:int", r"^(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)$", list("-+0123456789")),
    ("tag:yaml.org,2002:float",
     r"^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$",
     list("-+0123456789.")),
]:
    _Loader.add_implicit_resolver(_tag, re.compile(_rx), _first)


def _int12(loader, node):
    v = loader.construct_scalar(node)
    if v.startswith("0o"):
        return int(v[2:], 8)
    if v.startswith("0x"):
        return int(v[2:], 16)
    return int(v)


def _float12(loader, node):
    v = loader.construct_scalar(node).lower()
    return float(v.replace(".inf", "inf").replace(".nan", "nan"))


_Loader.add_constructor("tag:yaml.org,2002:int", _int12)
_Loader.add_constructor("tag:yaml.org,2002:float", _float12)


def load_yaml(text: str | bytes):
    raw = text.encode("utf-8") if isinstance(text, str) else text
    if len(raw) > MAX_YAML_BYTES:
        raise DocError("E_MANIFEST", "YAML document larger than 1 MiB")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise DocError("E_MANIFEST", "byte order mark is not allowed")
    try:
        docs = list(yaml.load_all(raw.decode("utf-8"), Loader=_Loader))
    except DocError:
        raise
    except (yaml.YAMLError, UnicodeDecodeError) as e:
        raise DocError("E_MANIFEST", f"YAML error: {str(e).splitlines()[0]}")
    if len(docs) != 1:
        raise DocError("E_MANIFEST", f"expected exactly one YAML document, found {len(docs)}")
    return docs[0]


# ----------------------------------------------------------------------------
# Manifest (OPENFLANGE.md) handling
# ----------------------------------------------------------------------------

ATTRIBUTION_TARGET = "https://openflange.org/"
IMPLEMENTATION_TYPES = {"builtin", "expression", "script", "executable", "http", "pipeline"}
FEATURES = {"windows", "processing-time-windows", "arrow", "variadic", "batch"}


def split_manifest(text: str):
    """Return (frontmatter_text, body). Raises E_MANIFEST if not fenced."""
    if text.startswith("﻿"):
        raise DocError("E_MANIFEST", "byte order mark is not allowed")
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        raise DocError("E_MANIFEST", "manifest must start with a '---' frontmatter fence")
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            return "\n".join(lines[1:i]) + "\n", "\n".join(lines[i + 1:])
    raise DocError("E_MANIFEST", "unterminated frontmatter")


def has_attribution(body: str) -> bool:
    """Approximation of pipe spec section 4.3 (visible Markdown hyperlink).

    Removes HTML comments, fenced and indented code blocks and code spans,
    then looks for an inline link, autolink or reference link whose
    destination is exactly https://openflange.org/ .
    """
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    out, fence, prev_blank = [], None, True
    for line in body.split("\n"):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and line.strip() == m.group(1):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        if (line.startswith("    ") or line.startswith("\t")) and prev_blank:
            continue  # indented code block (prev_blank stays True)
        prev_blank = line.strip() == ""
        out.append(line)
    text = "\n".join(out)
    text = re.sub(r"(`+)(?!`).*?(?<!`)\1(?!`)", "", text, flags=re.S)
    t = re.escape(ATTRIBUTION_TARGET)
    if re.search(r"(?<!!)\[[^\]\[]*[^\s\]\[][^\]\[]*\]\(\s*<?" + t + r">?(\s+(\"[^\"]*\"|'[^']*'))?\s*\)", text):
        return True
    if re.search(r"<" + t + r">", text):
        return True
    for m in re.finditer(r"^ {0,3}\[([^\]]+)\]:\s*<?" + t + r">?\s*(\"[^\"]*\")?\s*$", text, flags=re.M):
        label = re.escape(m.group(1))
        if re.search(r"(?<!!)\[[^\]]*\S[^\]]*\]\[" + label + r"\]", text, flags=re.I) or \
           re.search(r"(?<!!)(?<!\])\[" + label + r"\](\[\])?(?![\[(:])", text, flags=re.I):
            return True
    return False


def unsafe_path(p) -> bool:
    if not isinstance(p, str) or p == "":
        return True
    if p.startswith("/") or p.startswith("\\") or re.match(r"^[A-Za-z]:", p) or "\\" in p or "\x00" in p:
        return True
    depth = 0
    for seg in p.split("/"):
        if seg == "..":
            depth -= 1
            if depth < 0:
                return True
        elif seg not in ("", "."):
            depth += 1
    return False


def manifest_semantic_errors(fm: dict, body: str) -> set[str]:
    errs: set[str] = set()
    if not has_attribution(body):
        errs.add("E_ATTRIBUTION")
    impl = fm.get("implementation") or {}
    itype = impl.get("type")
    if itype not in IMPLEMENTATION_TYPES:
        errs.add("E_UNSUPPORTED")
    for feat in fm.get("requires") or []:
        if feat not in FEATURES:
            errs.add("E_UNSUPPORTED")
    paths = []
    if itype in ("script", "pipeline"):
        paths.append(impl.get("path"))
    if itype == "executable":
        c0 = (impl.get("command") or [""])[0]
        if "/" in c0:
            paths.append(c0)
    for ports in (fm.get("inputs") or {}, fm.get("outputs") or {}):
        for port in ports.values():
            sch = (port or {}).get("schema") or {}
            if "path" in sch:
                paths.append(sch["path"])
    if any(unsafe_path(p) for p in paths):
        errs.add("E_PATH")
    # Structural rules the schema cannot express.
    ins, outs = fm.get("inputs") or {}, fm.get("outputs") or {}
    if itype == "expression" and (len(ins) != 1 or len(outs) != 1):
        errs.add("E_MANIFEST")
    if fm.get("cardinality") == "one-to-one" and (len(ins) != 1 or len(outs) != 1 or fm.get("scope", "record") != "record"):
        errs.add("E_MANIFEST")
    if "batch" in fm:
        # Pipe specification, section 5.7: exactly one non-variadic item-stream input; executable or script only.
        only = next(iter(ins.values()), None) or {}
        if (len(ins) != 1 or itype not in ("executable", "script") or only.get("variadic")
                or port_kind(only) not in ("records", "values", "windows")):
            errs.add("E_MANIFEST")
        # delivery: file is for executables and interpreter scripts only.
        if fm["batch"].get("delivery") == "file" and not (
                itype == "executable" or (itype == "script" and impl.get("language") != "starlark")):
            errs.add("E_MANIFEST")
    if impl.get("usage") is True and itype == "script" and impl.get("language") == "starlark":
        # CLI specification, section 5.3: the usage endpoint belongs to the process protocol.
        errs.add("E_MANIFEST")
    if itype == "executable":
        # Per-batch placeholders (CLI specification, section 5.2); `{{` is a literal brace.
        toks = [t for arg in impl.get("command") or [] if isinstance(arg, str)
                for t in re.findall(r"\{\{|\{batch\.[A-Za-z0-9_.-]*\}", arg)]
        used = {t for t in toks if t != "{{"}
        first = [t for t in re.findall(r"\{\{|\{batch\.[A-Za-z0-9_.-]*\}", (impl.get("command") or [""])[0]) if t != "{{"]
        if used - {"{batch.input}", "{batch.output}"}:
            errs.add("E_MANIFEST")
        elif used and ((fm.get("batch") or {}).get("delivery") != "file" or "{batch.input}" not in used or first):
            errs.add("E_MANIFEST")
    if itype == "executable":
        if impl.get("stdin") is not None and impl["stdin"] not in ins:
            errs.add("E_MANIFEST")
        if impl.get("stdout") is not None and impl["stdout"] not in outs:
            errs.add("E_MANIFEST")
    for name, par in (fm.get("parameters") or {}).items():
        if param_declaration_errors(par):
            errs.add("E_MANIFEST")
        elif "default" in par and param_value_errors(par, par["default"]):
            errs.add("E_MANIFEST")
    return errs


def param_value_errors(par: dict, value) -> bool:
    t = par.get("type")
    ok = {
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "array": isinstance(value, list),
        "object": isinstance(value, dict),
    }.get(t, False)
    if not ok:
        return True
    if "enum" in par and value not in par["enum"]:
        return True
    if t in ("integer", "number"):
        if "minimum" in par and value < par["minimum"]:
            return True
        if "maximum" in par and value > par["maximum"]:
            return True
    if t == "string":  # lengths are counted in Unicode code points (Python str length)
        if "minLength" in par and len(value) < par["minLength"]:
            return True
        if "maxLength" in par and len(value) > par["maxLength"]:
            return True
        if "pattern" in par:
            try:
                if not re.search(par["pattern"], value):
                    return True
            except re.error:
                return True
    return False


def param_declaration_errors(par: dict) -> bool:
    """Structural rules for a parameter declaration that the schema cannot express."""
    string_keys = [k for k in ("minLength", "maxLength", "pattern") if k in par]
    if string_keys and par.get("type") != "string":
        return True
    if "minLength" in par and "maxLength" in par and par["minLength"] > par["maxLength"]:
        return True
    if "pattern" in par:
        if re.search(r"\(\?[=!<]|\\[1-9]", par["pattern"]):
            return True  # lookaround and backreferences are not RE2
        try:
            re.compile(par["pattern"])
        except re.error:
            return True
    if "minimum" in par and "maximum" in par and par["minimum"] > par["maximum"]:
        return True
    return False


# ----------------------------------------------------------------------------
# Schemas
# ----------------------------------------------------------------------------


class Schemas:
    def __init__(self):
        self.docs: dict[str, dict] = {}
        self.problems: list[str] = []
        for path in sorted((ROOT / "schemas").glob("*.json")):
            try:
                doc = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                self.problems.append(f"{path.name}: not JSON: {e}")
                continue
            if doc.get("$id") != SCHEMA_BASE + path.name:
                self.problems.append(f"{path.name}: $id must be {SCHEMA_BASE + path.name}")
            if doc.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
                self.problems.append(f"{path.name}: $schema must be the 2020-12 dialect")
            try:
                Draft202012Validator.check_schema(doc)
            except Exception as e:  # jsonschema.SchemaError
                self.problems.append(f"{path.name}: invalid schema: {str(e).splitlines()[0]}")
            self.docs[path.name] = doc
        self.registry = Registry().with_resources(
            (d["$id"], Resource.from_contents(d)) for d in self.docs.values() if "$id" in d)
        self.checker = FormatChecker()

    def kind_file(self, kind: str) -> str:
        return f"{kind}-v0.1.schema.json"

    def errors(self, kind: str, instance, pointer: str = "") -> list[str]:
        name = self.kind_file(kind)
        if name not in self.docs:
            return [f"no schema for kind {kind!r} ({name})"]
        schema = {"$ref": SCHEMA_BASE + name + pointer}
        v = Draft202012Validator(schema, registry=self.registry, format_checker=self.checker)
        try:
            return [f"/{'/'.join(str(p) for p in e.absolute_path)}: {e.message[:160]}" for e in v.iter_errors(instance)]
        except Exception as e:  # unresolvable $ref etc.
            return [f"schema failure: {e!r}"]

    def check_refs(self):
        """Exercise every schema once so that unresolvable $refs surface."""
        for name in self.docs:
            v = Draft202012Validator({"$ref": SCHEMA_BASE + name}, registry=self.registry)
            for probe in ({}, [], "x", 1, None):
                try:
                    list(v.iter_errors(probe))
                except Exception as e:
                    self.problems.append(f"{name}: {e!r}")
                    break
        # Walk all $ref strings and resolve them explicitly.
        resolver = self.registry.resolver()

        def walk(node, base):
            if isinstance(node, dict):
                ref = node.get("$ref")
                if isinstance(ref, str):
                    try:
                        resolver.lookup(ref if "://" in ref else base + ref)
                    except Exception as e:
                        self.problems.append(f"{base}: unresolvable $ref {ref}: {e!r}")
                for v2 in node.values():
                    walk(v2, base)
            elif isinstance(node, list):
                for v2 in node:
                    walk(v2, base)

        for d in self.docs.values():
            walk(d, d.get("$id", ""))


# ----------------------------------------------------------------------------
# Reporting
# ----------------------------------------------------------------------------


class Report:
    def __init__(self, verbose: bool):
        self.verbose = verbose
        self.sections: list[tuple[str, int, int]] = []
        self.failures: list[str] = []
        self._name, self._ok, self._bad = "", 0, 0

    def section(self, name: str):
        self._flush()
        self._name, self._ok, self._bad = name, 0, 0

    def _flush(self):
        if self._name:
            self.sections.append((self._name, self._ok, self._bad))

    def ok(self, what: str):
        self._ok += 1
        if self.verbose:
            print(f"  ok    {what}")

    def fail(self, what: str, why):
        self._bad += 1
        msg = f"{what}: {why if isinstance(why, str) else '; '.join(why[:4])}"
        self.failures.append(msg)
        print(f"  FAIL  {msg}")

    def check(self, cond: bool, what: str, why="check failed"):
        (self.ok(what) if cond else self.fail(what, why))

    def finish(self) -> int:
        self._flush()
        print()
        for name, ok, bad in self.sections:
            print(f"{'ok  ' if not bad else 'FAIL'} {name}: {ok} passed, {bad} failed")
        total_ok = sum(s[1] for s in self.sections)
        total_bad = sum(s[2] for s in self.sections)
        print(f"\n{'OK' if not total_bad else 'FAILED'}: {total_ok} checks passed, {total_bad} failed")
        return 1 if total_bad else 0


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# ----------------------------------------------------------------------------
# Fenced examples
# ----------------------------------------------------------------------------

FENCE_RE = re.compile(r"^(?P<indent> {0,3})(?P<fence>`{3,}|~{3,})(?P<info>[^`\n]*)$")


def fenced_blocks(text: str):
    """Yield (line_no, info, content) for each fenced code block."""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        fence, info, start = m.group("fence"), m.group("info").strip(), i
        i += 1
        buf = []
        while i < len(lines) and not (lines[i].strip().startswith(fence[0] * len(fence)) and set(lines[i].strip()) == {fence[0]}):
            buf.append(lines[i])
            i += 1
        i += 1
        yield start + 1, info, "\n".join(buf) + "\n"


def _check_cardinality_bounds(obj, path: str, errs: list[str]) -> None:
    if isinstance(obj, dict):
        for min_k, max_k in (("min", "max"), ("minItems", "maxItems")):
            lo, hi = obj.get(min_k), obj.get(max_k)
            if isinstance(lo, int) and not isinstance(lo, bool) and isinstance(hi, int) and not isinstance(hi, bool):
                if lo > hi:
                    errs.append(f"{path}: {min_k} ({lo}) must not exceed {max_k} ({hi})")
        for k, v in obj.items():
            _check_cardinality_bounds(v, f"{path}.{k}" if path else str(k), errs)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            _check_cardinality_bounds(item, f"{path}[{idx}]", errs)


def flow_semantic_errors(doc: dict) -> list[str]:
    """Check semantic graph integrity for openflange.org/flow/v0.1 documents."""
    errs: list[str] = []
    systems = doc.get("systems") or {}
    baseline = doc.get("baseline")
    if isinstance(baseline, dict) and str(baseline.get("ref", "")).strip() == "HEAD":
        errs.append("baseline.ref: symbolic ref 'HEAD' is forbidden; pin an immutable commit SHA or tag")
    seen_port_ids: set[str] = set()
    for sys_id, sys_obj in systems.items():
        if not isinstance(sys_obj, dict):
            continue
        for direction in ("inputs", "outputs"):
            ports = sys_obj.get(direction) or {}
            if not isinstance(ports, dict):
                continue
            for port_name, port_obj in ports.items():
                if isinstance(port_obj, dict):
                    pid = port_obj.get("id")
                    if pid:
                        if pid in seen_port_ids:
                            errs.append(f"systems.{sys_id}.{direction}.{port_name}: duplicate port id {pid!r}")
                        seen_port_ids.add(pid)
    seen_edges: set[str] = set()
    for idx, edge in enumerate(doc.get("flows") or []):
        eid = edge.get("id")
        if eid:
            if eid in seen_edges:
                errs.append(f"flows[{idx}]: duplicate flow edge id {eid!r}")
            seen_edges.add(eid)
        src = edge.get("from", "")
        if ".outputs." in src:
            sys_id, port_id = src.split(".outputs.", 1)
            if sys_id not in systems:
                errs.append(f"flows[{idx}].from: unknown producer system {sys_id!r}")
            elif port_id not in ((systems[sys_id].get("outputs") or {})):
                errs.append(f"flows[{idx}].from: system {sys_id!r} has no output port {port_id!r}")
        dst = edge.get("to", "")
        if ".inputs." in dst:
            sys_id, port_id = dst.split(".inputs.", 1)
            if sys_id not in systems:
                errs.append(f"flows[{idx}].to: unknown consumer system {sys_id!r}")
            elif port_id not in ((systems[sys_id].get("inputs") or {})):
                errs.append(f"flows[{idx}].to: system {sys_id!r} has no input port {port_id!r}")
    _check_cardinality_bounds(doc, "", errs)
    return errs


def check_example(schemas: Schemas, rep: Report, where: str, lang: str, kind: str, flags: set[str], content: str):
    invalid = "invalid" in flags
    problems: list[str] = []
    try:
        if kind == "manifest":  # a complete OPENFLANGE.md document
            fm_text, body = split_manifest(content)
            fm = load_yaml(fm_text)
            problems = schemas.errors("pipe", fm)
            if not problems:
                problems = sorted(manifest_semantic_errors(fm, body))
        elif lang == "ndjson":
            for n, line in enumerate(content.splitlines(), 1):
                if line.strip() == "":
                    problems.append(f"line {n}: blank line")
                    continue
                problems += [f"line {n}{e}" for e in schemas.errors(kind, json.loads(line))]
        else:
            data = json.loads(content) if lang == "json" else load_yaml(content)
            problems = schemas.errors(kind, data)
            if kind == "pipe" and not problems:
                problems = sorted(manifest_semantic_errors(data, f"[OpenFlange]({ATTRIBUTION_TARGET})"))
            elif kind == "flow" and not problems:
                problems = sorted(flow_semantic_errors(data))
    except DocError as e:
        problems = [str(e)]
    except json.JSONDecodeError as e:
        problems = [f"JSON error: {e}"]
    if invalid:
        rep.check(bool(problems), f"{where} [{kind}, expected invalid]", "example marked invalid but it validates")
    else:
        rep.check(not problems, f"{where} [{kind}]", problems)


def check_doc_examples(schemas: Schemas, rep: Report):
    files = sorted(ROOT.glob("specs/*/*.md")) + sorted(ROOT.glob("rfcs/*.md")) + sorted(ROOT.glob("*.md")) \
        + sorted(ROOT.glob("conformance/*.md"))
    count = 0
    for path in files:
        for line_no, info, content in fenced_blocks(path.read_text(encoding="utf-8")):
            parts = info.split()
            marker = [p for p in parts if p.startswith("openflange:")]
            if not marker:
                continue
            count += 1
            kind = marker[0].split(":", 1)[1]
            check_example(schemas, rep, f"{rel(path)}:{line_no}", parts[0], kind, set(parts[1:]), content)
    rep.check(count > 0, "tagged examples found in specs", "no openflange:<kind> examples found")


SPEC_NAMES = ["pipe", "pipeline", "cli", "http", "registry", "std", "test", "lock", "package", "layout"]
SPEC_URL = "https://openflange.org/"


def heading_slugs(text: str) -> set[str]:
    """Fragment identifiers of a Markdown document (the rule stated in each spec, section 1.2)."""
    slugs: set[str] = set()
    in_fence = False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        m = None if in_fence else re.match(r"^#{1,6}\s+(.*?)\s*#*$", line)
        if m:
            title = re.sub(r"[`*]", "", m.group(1)).lower()
            slug = re.sub(r"[^a-z0-9 _-]", "", title).replace(" ", "-")
            slugs.add(slug)
    return slugs


def check_spec_structure(rep: Report):
    """Self-containment rules: published-at statement, At a glance, minimal example, absolute cross-references."""
    texts = {n: (ROOT / "specs" / n / "v0.1.md").read_text(encoding="utf-8") for n in SPEC_NAMES
             if (ROOT / "specs" / n / "v0.1.md").exists()}
    slugs = {n: heading_slugs(t) for n, t in texts.items()}
    for name, text in texts.items():
        problems = []
        if f"This document is published at <{SPEC_URL}{name}/v0.1>" not in text:
            problems.append("missing published-at statement")
        for heading in ("## At a glance", "## Minimal example", "## 1. Introduction", "### 1.2 Citing this document"):
            if heading not in text:
                problems.append(f"missing heading {heading!r}")
        if re.search(r"\]\((\.\./|#)", text):
            problems.append("relative cross-reference; use absolute https://openflange.org/<name>/v0.1#anchor links")
        if re.search(r"!\[[^\]]*\]\(", re.sub(r"`[^`\n]*`", "", text)):
            problems.append("images are not allowed in specifications")
        for m in re.finditer(r"https://openflange\.org/([a-z]+)/v0\.1(?:#([A-Za-z0-9_-]+))?", text):
            target, frag = m.group(1), m.group(2)
            if target not in texts:
                problems.append(f"link to unknown specification {target!r}")
            elif frag and frag not in slugs[target]:
                problems.append(f"broken anchor {target}/v0.1#{frag}")
        for m in re.finditer(r"https://openflange\.org/schemas/([A-Za-z0-9._-]+\.json)", text):
            if not (ROOT / "schemas" / m.group(1)).exists():
                problems.append(f"link to missing schema {m.group(1)}")
        rep.check(not problems, f"specs/{name}/v0.1.md structure and cross-references", sorted(set(problems)))


def check_spec_frontmatter(rep: Report):
    want = ["title", "spec", "version", "status", "updated", "summary"]
    for name in SPEC_NAMES:
        path = ROOT / "specs" / name / "v0.1.md"
        if not path.exists():
            rep.fail(f"specs/{name}/v0.1.md", "missing")
            continue
        try:
            fm = load_yaml(split_manifest(path.read_text(encoding="utf-8"))[0])
        except DocError as e:
            rep.fail(rel(path), str(e))
            continue
        problems = [k for k in want if not isinstance(fm.get(k), str) or not fm.get(k)]
        if fm.get("spec") != f"openflange.org/{name}/v0.1":
            problems.append("spec id")
        if fm.get("version") != "0.1.0-draft" or fm.get("status") != "experimental":
            problems.append("version/status")
        rep.check(not problems, f"{rel(path)} frontmatter", [f"bad or missing: {p}" for p in problems])


def check_baseline(schemas: Schemas, rep: Report):
    # 1. Concrete JSON blocks of the baseline, verbatim.
    base = ROOT / "project" / "CONTRACT-BASELINE.md"
    if base.exists():
        for line_no, info, content in fenced_blocks(base.read_text(encoding="utf-8")):
            if info != "json":
                continue
            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict) and data.get("spec") == "openflange.org/cli/v0.1":
                rep.check(not (p := schemas.errors("cli-config", data)), f"{rel(base)}:{line_no} [cli-config, verbatim]", p)
    # 2. Transcribed examples.
    index = ROOT / "examples" / "index.yaml"
    if not index.exists():
        rep.fail("examples/index.yaml", "missing")
        return
    for item in load_yaml(index.read_text(encoding="utf-8"))["examples"]:
        path = ROOT / "examples" / item["file"]
        kind = item["schema"]
        text = path.read_text(encoding="utf-8")
        lang = {".json": "json", ".ndjson": "ndjson"}.get(path.suffix, "yaml")
        if path.name == "OPENFLANGE.md":
            kind = "manifest"
        check_example(schemas, rep, rel(path), lang, kind, set(), text)


# ----------------------------------------------------------------------------
# Pipe model + structural pipeline checker
# ----------------------------------------------------------------------------

RESERVED_NODE_IDS = {"inputs", "outputs", "params", "env", "std", "builtin"}
NODE_RE = r"[a-z][a-z0-9_-]{0,63}"
PORT_RE = r"[a-zA-Z][a-zA-Z0-9_]{0,63}"
SCALAR_TYPES = {"string", "integer", "number", "boolean", "null"}


def port_kind(port: dict) -> str:
    if port.get("kind"):
        return port["kind"]
    sch = port.get("schema") or {}
    d = sch.get("definition")
    if sch.get("format", "json-schema") == "json-schema" and isinstance(d, dict):
        t = d.get("type")
        types = set(t if isinstance(t, list) else [t]) if t else set()
        if types and types <= SCALAR_TYPES:
            return "values"
    return "records"


def json_types(port: dict):
    sch = port.get("schema") or {}
    d = sch.get("definition")
    if sch.get("format", "json-schema") != "json-schema" or not isinstance(d, dict) or "type" not in d:
        return None
    t = d["type"]
    return set(t if isinstance(t, list) else [t])


def schema_relation(producer: dict, consumer: dict) -> str:
    """'ok' | 'warn' | 'error' per pipeline spec (schema compatibility)."""
    pk, ck = port_kind(producer), port_kind(consumer)
    if pk != ck and {pk, ck} != {"records", "values"}:
        return "error"
    ps, cs = producer.get("schema"), consumer.get("schema")
    if not ps or not cs:
        return "ok"
    if ps.get("format", "json-schema") != cs.get("format", "json-schema"):
        return "warn"
    pt, ct = json_types(producer), json_types(consumer)
    if pt and ct:
        widened = set(ct) | ({"integer"} if "number" in ct else set())
        if not (pt & widened):
            return "error"
    return "ok" if ps == cs else "warn"


def media_types(port: dict) -> set[str]:
    default = {
        "records": "application/x-ndjson", "values": "application/x-ndjson",
        "batches": "application/vnd.apache.arrow.stream",
        "windows": 'application/x-ndjson; profile="openflange-windows"',
        "text": "text/plain; charset=utf-8", "binary": "application/octet-stream",
    }[port_kind(port)]
    return {("application/x-ndjson" if m == "application/jsonl" else m) for m in (port.get("mediaTypes") or [default])}


class Pipe:
    def __init__(self, fm: dict, directory: Path | None):
        self.fm, self.dir = fm, directory
        self.inputs = {k: (v or {}) for k, v in (fm.get("inputs") or {}).items()}
        self.outputs = {k: (v or {}) for k, v in (fm.get("outputs") or {}).items()}
        self.parameters = fm.get("parameters") or {}

    def required_permissions(self) -> dict:
        perms = json.loads(json.dumps(self.fm.get("permissions") or {}))
        impl = self.fm.get("implementation") or {}
        if impl.get("type") == "executable" or (impl.get("type") == "script" and impl.get("language") != "starlark"):
            perms["subprocess"] = True
        if impl.get("type") == "http":
            m = re.match(r"^(https?)://([^/:]+)(?::([0-9]+))?", impl.get("url", ""))
            if m:
                host, port = m.group(2), m.group(3) or ("443" if m.group(1) == "https" else "80")
                perms.setdefault("network", []).append(f"{host}:{port}")
                perms.setdefault("remoteData", []).append(host)
        return perms


def missing_grants(required: dict, grants: dict) -> list[str]:
    missing = []
    if required.get("subprocess") and not grants.get("subprocess"):
        missing.append("subprocess")
    for key in ("network", "environment", "secrets", "remoteData"):
        missing += [f"{key}:{v}" for v in required.get(key) or [] if v not in (grants.get(key) or [])]
    for mode in ("read", "write"):
        need = (required.get("filesystem") or {}).get(mode) or []
        have = (grants.get("filesystem") or {}).get(mode) or []
        missing += [f"filesystem.{mode}:{v}" for v in need if v not in have]
    return missing


class Workspace:
    """Resolves the references used by conformance fixtures: local paths and std:."""

    def __init__(self, schemas: Schemas):
        self.schemas = schemas
        self.std: dict[str, Pipe] = {}
        std_spec = ROOT / "specs" / "std" / "v0.1.md"
        if std_spec.exists():
            for _, info, content in fenced_blocks(std_spec.read_text(encoding="utf-8")):
                if "openflange:pipe" in info.split() and "invalid" not in info.split():
                    try:
                        fm = load_yaml(content)
                    except DocError:
                        continue
                    name = (fm.get("implementation") or {}).get("name", "")
                    if name.startswith("std:"):
                        self.std[name[4:]] = Pipe(fm, None)

    def load_manifest(self, path: Path) -> Pipe:
        fm_text, _ = split_manifest(path.read_text(encoding="utf-8"))
        fm = load_yaml(fm_text)
        errs = self.schemas.errors("pipe", fm)
        if errs:
            raise DocError("E_MANIFEST", f"{path}: {errs[0]}")
        return Pipe(fm, path.parent)

    def resolve(self, ref: str, base: Path):
        """Return (Pipe | None, error_code | None). None/None = not checkable here."""
        if ref.startswith("std:"):
            name = ref[4:].split("@")[0]
            return (self.std[name], None) if name in self.std else (None, "E_REF")
        if ref.startswith("./") or ref.startswith("../") or ref in (".", ".."):
            target = (base / ref)
            if target.is_dir():
                target = target / "OPENFLANGE.md"
            if not target.is_file():
                return None, "E_REF"
            try:
                return self.load_manifest(target), None
            except DocError as e:
                return None, e.code
        return None, None


def check_pipeline(ws: Workspace, doc: dict, base: Path, external: Pipe | None, parent_grants: dict | None = None,
                   depth: int = 0) -> tuple[set[str], set[str], list[str]]:
    """Structural compile of a pipeline document. Returns (errors, warnings, notes)."""
    errors: set[str] = set()
    warnings: set[str] = set()
    notes: list[str] = []

    def err(code, msg):
        errors.add(code)
        notes.append(f"{code} {msg}")

    nodes = doc.get("nodes") or {}
    enclosing_params = external.parameters if external else (doc.get("parameters") or {})
    pipes: dict[str, Pipe | None] = {}
    for nid, node in nodes.items():
        if nid in RESERVED_NODE_IDS:
            err("E_RESERVED", f"node id {nid!r} is reserved")
        pipe, code = ws.resolve(node["pipe"], base)
        if code:
            err(code, f"node {nid}: cannot resolve {node['pipe']!r}")
        pipes[nid] = pipe

    consumers: dict[tuple[str, str], int] = {}
    used_inputs: set[str] = set()
    graph: dict[str, set[str]] = {n: set() for n in nodes}

    def source(src: str, where: str):
        """Return the producing port dict, or None if unknown/unchecked."""
        m = re.fullmatch(rf"inputs\.({PORT_RE})", src)
        if m:
            name = m.group(1)
            used_inputs.add(name)
            if external is not None:
                if name not in external.inputs:
                    err("E_REF", f"{where}: unknown pipeline input {name!r}")
                    return None
                return external.inputs[name]
            return {"kind": "records"}
        m = re.fullmatch(rf"({NODE_RE})\.outputs\.({PORT_RE})", src)
        if m:
            nid, port = m.groups()
            if nid not in nodes:
                err("E_REF", f"{where}: unknown node {nid!r}")
                return None
            pipe = pipes[nid]
            if pipe is None:
                return None
            if port not in pipe.outputs:
                err("E_REF", f"{where}: node {nid} has no output {port!r}")
                return None
            if ((nodes[nid].get("outputs") or {}).get(port) or {}).get("enabled") is False:
                err("E_REF", f"{where}: output {nid}.outputs.{port} is disabled")
            consumers[(nid, port)] = consumers.get((nid, port), 0) + 1
            return {"_node": nid, **pipe.outputs[port]}
        if re.fullmatch(rf"({NODE_RE})\.inputs\.({PORT_RE})", src) or re.fullmatch(rf"outputs\.({PORT_RE})", src):
            err("E_DIRECTION", f"{where}: {src!r} is not a producer")
            return None
        err("E_REF", f"{where}: malformed source {src!r}")
        return None

    for nid, node in nodes.items():
        pipe = pipes[nid]
        mapped = node.get("inputs") or {}
        for port, mapping in mapped.items():
            where = f"{nid}.inputs.{port}"
            frm = mapping if isinstance(mapping, str) else mapping["from"]
            srcs = frm if isinstance(frm, list) else [frm]
            cport = pipe.inputs.get(port) if pipe else None
            if pipe is not None and cport is None:
                err("E_REF", f"{where}: pipe has no input {port!r}")
            if isinstance(frm, list):
                if cport is not None and not cport.get("variadic"):
                    err("E_DUPLICATE", f"{where}: several producers for a non-variadic input")
                if len(set(srcs)) != len(srcs):
                    err("E_DUPLICATE", f"{where}: producer listed twice")
            for s in srcs:
                prod = source(s, where)
                if prod is None:
                    continue
                if "_node" in prod:
                    graph[nid].add(prod["_node"])
                if cport is not None:
                    relation = schema_relation(prod, cport)
                    if relation == "error":
                        err("E_SCHEMA", f"{where}: incompatible with {s}")
                    elif relation == "warn":
                        warnings.add("W_SCHEMA")
                    if relation != "error" and not (media_types(prod) & media_types(cport)):
                        err("E_MEDIA", f"{where}: no common media type with {s}")
        if pipe is None:
            continue
        for port, spec in pipe.inputs.items():
            if spec.get("required", True) and port not in mapped:
                err("E_UNCONNECTED", f"{nid}.inputs.{port}: required input has no producer")
        # parameters
        given = node.get("parameters") or {}
        for name, value in given.items():
            par = pipe.parameters.get(name)
            if par is None:
                err("E_PARAM", f"{nid}: unknown parameter {name!r}")
                continue
            if isinstance(value, dict) and len(value) == 1 and next(iter(value)) in ("$param", "$env", "$expr"):
                if "$param" in value and value["$param"] not in enclosing_params:
                    err("E_PARAM", f"{nid}.{name}: unknown enclosing parameter {value['$param']!r}")
                if "$env" in value and value["$env"] not in ((node.get("grants") or {}).get("environment") or []):
                    err("E_PERMISSION", f"{nid}.{name}: $env {value['$env']} needs an environment grant")
                continue
            if param_value_errors(par, value):
                err("E_PARAM", f"{nid}.{name}: value {value!r} violates the declaration")
        for name, par in pipe.parameters.items():
            if par.get("required") and "default" not in par and name not in given:
                err("E_PARAM", f"{nid}: missing required parameter {name!r}")
        # batch settings (Pipeline specification, section 3.8): tighten only
        if "batch" in node:
            declared = pipe.fm.get("batch")
            if declared is None:
                err("E_PARAM", f"{nid}: batch settings on a pipe that does not declare batch mode")
            else:
                if node["batch"].get("maxItems", 1) > declared["maxItems"]:
                    err("E_PARAM", f"{nid}: batch.maxItems loosens the declared {declared['maxItems']}")
                if node["batch"].get("maxWaitMs", 0) > declared.get("maxWaitMs", 0):
                    err("E_PARAM", f"{nid}: batch.maxWaitMs loosens the declared {declared.get('maxWaitMs', 0)}")
        # permissions
        grants = node.get("grants") or {}
        need = pipe.required_permissions()
        for secret in node.get("secrets") or {}:
            if secret not in (need.get("secrets") or []):
                err("E_PARAM", f"{nid}: secret {secret!r} is not declared by the pipe")
        miss = missing_grants(need, grants)
        if miss:
            err("E_PERMISSION", f"{nid}: not granted: {', '.join(miss)}")
        if parent_grants is not None and missing_grants(grants, parent_grants):
            err("E_PERMISSION", f"{nid}: grants exceed the enclosing composite's grants")
        # nested composites
        impl = pipe.fm.get("implementation") or {}
        if impl.get("type") == "pipeline" and pipe.dir is not None:
            if depth > 16:
                err("E_CYCLE", f"{nid}: composite nesting too deep")
            elif unsafe_path(impl.get("path")):
                err("E_PATH", f"{nid}: unsafe implementation.path")
            else:
                inner_path = pipe.dir / impl["path"]
                try:
                    inner = load_yaml(inner_path.read_text(encoding="utf-8"))
                    serr = ws.schemas.errors("pipeline", inner)
                    if serr:
                        err("E_MANIFEST", f"{nid}: {serr[0]}")
                    else:
                        e2, w2, n2 = check_pipeline(ws, inner, inner_path.parent, pipe, grants, depth + 1)
                        errors.update(e2)
                        warnings.update(w2)
                        notes.extend(f"{nid}/{n}" for n in n2)
                except DocError as e:
                    err(e.code, f"{nid}: {e}")
                except OSError as e:
                    err("E_REF", f"{nid}: {e}")

    # pipeline outputs
    outs = doc.get("outputs") or {}
    for name, mapping in outs.items():
        mapping = {"from": mapping} if isinstance(mapping, str) else mapping
        prod = source(mapping["from"], f"outputs.{name}")
        if external is not None:
            if name not in external.outputs:
                err("E_REF", f"outputs.{name}: not declared by the manifest")
            elif prod is not None and schema_relation(prod, external.outputs[name]) == "error":
                err("E_SCHEMA", f"outputs.{name}: incompatible with {mapping['from']}")
    if external is not None:
        for name in external.outputs:
            if name not in outs:
                err("E_UNCONNECTED", f"manifest output {name!r} has no mapping in the pipeline")

    # output controls + required outputs
    for nid, node in nodes.items():
        pipe = pipes[nid]
        if pipe is None:
            continue
        controls = node.get("outputs") or {}
        for port, ctl in controls.items():
            if port not in pipe.outputs:
                err("E_REF", f"{nid}.outputs.{port}: pipe has no such output")
        for port, spec in pipe.outputs.items():
            ctl = controls.get(port) or {}
            required = spec.get("required", True)
            if required and ctl.get("enabled") is False:
                err("E_UNCONNECTED", f"{nid}.outputs.{port}: a required output cannot be disabled")
            elif required and not consumers.get((nid, port)) and not ctl.get("discard"):
                err("E_UNCONNECTED", f"{nid}.outputs.{port}: required output has no consumer and no discard")

    # cycles
    state: dict[str, int] = {}

    def visit(n):
        state[n] = 1
        for m in graph[n]:
            if state.get(m) == 1 or (state.get(m) is None and visit(m)):
                return True
        state[n] = 2
        return False

    if any(state.get(n) is None and visit(n) for n in graph):
        err("E_CYCLE", "the node graph contains a cycle")
    return errors, warnings, notes


# ----------------------------------------------------------------------------
# Conformance fixtures
# ----------------------------------------------------------------------------

STAGES = ("parse", "schema", "semantic")


def load_expect(case: Path, rep: Report):
    path = case / "expect.yaml"
    if not path.exists():
        return None
    try:
        exp = load_yaml(path.read_text(encoding="utf-8"))
    except DocError as e:
        rep.fail(rel(path), str(e))
        return None
    if not isinstance(exp, dict) or not isinstance(exp.get("errors"), list):
        rep.fail(rel(path), "expect.yaml must contain an `errors` list")
        return None
    return exp


def check_conformance_manifests(schemas: Schemas, rep: Report):
    base = ROOT / "conformance" / "manifests"
    for case in sorted((base / "valid").glob("*/")):
        path = case / "OPENFLANGE.md"
        what = rel(case)
        try:
            fm_text, body = split_manifest(path.read_text(encoding="utf-8"))
            fm = load_yaml(fm_text)
        except (DocError, OSError) as e:
            rep.fail(what, str(e))
            continue
        problems = schemas.errors("pipe", fm) or sorted(manifest_semantic_errors(fm, body))
        rep.check(not problems, what, problems)
    for case in sorted((base / "invalid").glob("*/")):
        what = rel(case)
        exp = load_expect(case, rep)
        if exp is None:
            rep.fail(what, "missing or malformed expect.yaml")
            continue
        want, stage = set(exp["errors"]), exp.get("stage")
        if stage not in STAGES or not want:
            rep.fail(what, "expect.yaml needs a non-empty `errors` list and `stage: parse|schema|semantic`")
            continue
        try:
            raw = (case / "OPENFLANGE.md").read_bytes()
            fm_text, body = split_manifest(raw.decode("utf-8"))
            fm = load_yaml(fm_text)
        except DocError as e:
            rep.check(stage == "parse" and want == {e.code}, what, f"parse stage gave {e.code}, expected {sorted(want)} at {stage}")
            continue
        if stage == "parse":
            rep.fail(what, "expected a parse-stage failure but the document parses")
            continue
        serr = schemas.errors("pipe", fm)
        if stage == "schema":
            rep.check(bool(serr) and want == {"E_MANIFEST"}, what,
                      "expected a schema failure reported as E_MANIFEST" if not serr else "schema-stage cases must expect exactly [E_MANIFEST]")
            continue
        if serr:
            rep.fail(what, ["semantic-stage case must pass the schema"] + serr)
            continue
        got = manifest_semantic_errors(fm, body)
        rep.check(got == want, what, f"tool found {sorted(got)}, expect.yaml says {sorted(want)}")


def pipeline_case(ws: Workspace, case: Path):
    """Return (stage, errors, warnings, notes) for a pipeline fixture directory."""
    schemas = ws.schemas
    external = None
    pipeline_path = case / "pipeline.yaml"
    try:
        if (case / "OPENFLANGE.md").exists():
            fm_text, body = split_manifest((case / "OPENFLANGE.md").read_text(encoding="utf-8"))
            fm = load_yaml(fm_text)
            serr = schemas.errors("pipe", fm)
            if serr:
                return "schema", {"E_MANIFEST"}, set(), serr
            merr = manifest_semantic_errors(fm, body)
            if merr:
                return "semantic", merr, set(), []
            external = Pipe(fm, case)
            pipeline_path = case / fm["implementation"]["path"]
        doc = load_yaml(pipeline_path.read_text(encoding="utf-8"))
    except DocError as e:
        return "parse", {e.code}, set(), [str(e)]
    serr = schemas.errors("pipeline", doc)
    if serr:
        return "schema", {"E_MANIFEST"}, set(), serr
    if external is None and "spec" not in doc:
        return "semantic", {"E_MANIFEST"}, set(), ["standalone pipeline without spec"]
    errors, warnings, notes = check_pipeline(ws, doc, pipeline_path.parent, external)
    return "semantic", errors, warnings, notes


def check_conformance_pipelines(ws: Workspace, rep: Report):
    base = ROOT / "conformance" / "pipelines"
    for validity in ("valid", "invalid"):
        for case in sorted((base / validity).glob("*/")):
            what = rel(case)
            exp = load_expect(case, rep)
            if exp is None:
                rep.fail(what, "missing or malformed expect.yaml")
                continue
            stage, errors, warnings, notes = pipeline_case(ws, case)
            want = set(exp["errors"])
            if validity == "valid":
                ok = not errors and not want and set(exp.get("warnings") or []) == warnings
                rep.check(ok, what, notes or f"errors={sorted(errors)} warnings={sorted(warnings)} expect={exp}")
            else:
                ok = bool(want) and errors == want and exp.get("stage") == stage
                rep.check(ok, what, f"tool found {sorted(errors)} at {stage}; expect.yaml says {sorted(want)} at {exp.get('stage')}; {notes[:3]}")
            # every manifest inside a pipeline fixture must itself be a valid manifest
            for m in sorted(case.glob("pipes/**/OPENFLANGE.md")):
                try:
                    fm_text, body = split_manifest(m.read_text(encoding="utf-8"))
                    fm = load_yaml(fm_text)
                    problems = schemas_errors_all(ws.schemas, fm, body)
                except DocError as e:
                    problems = [str(e)]
                if problems:
                    rep.fail(rel(m), problems)


def schemas_errors_all(schemas: Schemas, fm: dict, body: str) -> list[str]:
    return schemas.errors("pipe", fm) or sorted(manifest_semantic_errors(fm, body))


def check_conformance_runs(ws: Workspace, rep: Report):
    base = ROOT / "conformance" / "runs"
    files = sorted(base.rglob("*.test.yaml"))
    rep.check(bool(files), "conformance/runs has test files", "no *.test.yaml found")
    for path in files:
        what = rel(path)
        try:
            doc = load_yaml(path.read_text(encoding="utf-8"))
        except DocError as e:
            rep.fail(what, str(e))
            continue
        problems = ws.schemas.errors("test", doc)
        if problems:
            rep.fail(what, problems)
            continue
        default = ".." if path.parent.name == "tests" else "."
        ref = doc.get("pipe", default)
        target = None
        cand = path.parent / ref
        if ref.startswith("std:"):
            target, code = ws.resolve(ref, path.parent)
            if code:
                problems.append(f"unknown std pipe {ref}")
        elif cand.is_file() and cand.suffix in (".yaml", ".yml"):
            stage, errors, _, notes = pipeline_case(ws, cand.parent) if cand.name == "pipeline.yaml" else ("", {"?"}, set(), ["pipeline target must be named pipeline.yaml"])
            if errors:
                problems.append(f"target pipeline does not validate: {sorted(errors)} {notes[:3]}")
            pdoc = load_yaml(cand.read_text(encoding="utf-8"))
            ins = sorted(set(re.findall(rf"inputs\.({PORT_RE})", json.dumps(pdoc))))
            target = Pipe({"inputs": {i: {} for i in ins}, "outputs": {o: {} for o in (pdoc.get("outputs") or {})},
                           "parameters": pdoc.get("parameters") or {}}, cand.parent)
        else:
            mpath = cand / "OPENFLANGE.md" if cand.is_dir() else cand
            if not mpath.is_file():
                problems.append(f"target {ref!r} not found")
            else:
                try:
                    fm_text, body = split_manifest(mpath.read_text(encoding="utf-8"))
                    fm = load_yaml(fm_text)
                    problems += schemas_errors_all(ws.schemas, fm, body)
                    target = Pipe(fm, mpath.parent)
                    impl = fm.get("implementation") or {}
                    if impl.get("type") == "pipeline" and not problems:
                        # Node grants are supplied by the test (grants/trusted), so E_PERMISSION is not checked here.
                        stage, errors, _, notes = pipeline_case(ws, mpath.parent)
                        if errors - {"E_PERMISSION"}:
                            problems.append(f"composite does not validate: {sorted(errors)} {notes[:3]}")
                    if impl.get("type") == "script" and not (mpath.parent / impl["path"]).is_file():
                        problems.append(f"script {impl['path']} not found")
                except DocError as e:
                    problems.append(str(e))
        for t in doc["tests"]:
            tn = t["name"]
            expect = t.get("expect") or {}
            compile_error = (expect.get("error") or {}).get("code") in ("E_PARAM", "E_PERMISSION", "E_UNCONNECTED")
            for port, spec in (t.get("inputs") or {}).items():
                if target and port not in target.inputs:
                    problems.append(f"{tn}: unknown input port {port!r}")
                if "file" in spec and (unsafe_path(spec["file"]) or not (path.parent / spec["file"]).is_file()):
                    problems.append(f"{tn}: input file {spec['file']!r} not found")
                if "file" in spec and (path.parent / spec["file"]).suffix == ".ndjson":
                    problems += ndjson_problems(path.parent / spec["file"])
            for port, spec in (expect.get("outputs") or {}).items():
                if target and port not in target.outputs:
                    problems.append(f"{tn}: unknown output port {port!r}")
                if target and spec.get("disabled") and target.outputs.get(port, {}).get("required", True):
                    problems.append(f"{tn}: output {port!r} is required and cannot be disabled")
                if "file" in spec and (unsafe_path(spec["file"]) or not (path.parent / spec["file"]).is_file()):
                    problems.append(f"{tn}: expected file {spec['file']!r} not found")
                if "file" in spec and (path.parent / spec["file"]).suffix == ".ndjson":
                    problems += ndjson_problems(path.parent / spec["file"])
                if "schema" in spec:
                    try:
                        Draft202012Validator.check_schema(spec["schema"])
                    except Exception as e:
                        problems.append(f"{tn}: bad schema assertion: {str(e).splitlines()[0]}")
                if "count" in spec and "values" in spec and spec["count"] != len(spec["values"]):
                    problems.append(f"{tn}: count disagrees with values on {port!r}")
            if target and not compile_error and "batch" in t:
                declared = target.fm.get("batch")
                if declared is None:
                    problems.append(f"{tn}: batch settings but the target does not declare batch mode (and the test does not expect E_PARAM)")
                elif (t["batch"].get("maxItems", 1) > declared["maxItems"]
                      or t["batch"].get("maxWaitMs", 0) > declared.get("maxWaitMs", 0)):
                    problems.append(f"{tn}: batch settings loosen the target's declaration (and the test does not expect E_PARAM)")
            if target and not compile_error:
                for name, value in (t.get("parameters") or {}).items():
                    par = target.parameters.get(name)
                    if par is None:
                        problems.append(f"{tn}: unknown parameter {name!r}")
                    elif param_value_errors(par, value):
                        problems.append(f"{tn}: parameter {name!r} violates its declaration but the test does not expect E_PARAM")
                for port, spec in target.inputs.items():
                    if spec.get("required", True) and port not in (t.get("inputs") or {}):
                        problems.append(f"{tn}: required input {port!r} not supplied")
            if expect.get("status", "completed") == "completed" and "error" in expect:
                problems.append(f"{tn}: error expected but status is completed")
        names = [t["name"] for t in doc["tests"]]
        if len(set(names)) != len(names):
            problems.append("duplicate test names")
        rep.check(not problems, f"{what} ({len(doc['tests'])} tests)", problems)


def check_sibling_registry(schemas: Schemas, rep: Report):
    """Validate the sibling registry repository (read-only) when it is checked out next to this one."""
    reg = ROOT.parent / "registry"
    if not (reg / "pipes").is_dir() or not (reg / "publishers").is_dir():
        print("  note  sibling registry repository not found; skipped")
        return
    def one(path: Path, kind: str, pointer: str = "", data=None):
        try:
            if data is None:
                data = json.loads(path.read_text(encoding="utf-8")) if path.suffix == ".json" else load_yaml(path.read_bytes())
            problems = schemas.errors(kind, data, pointer)
        except (DocError, json.JSONDecodeError) as e:
            problems = [str(e)]
        rep.check(not problems, f"../registry/{path.relative_to(reg)} [{kind}]", problems)
    # inGitDB layout (registry spec 3.2): records only, never the collection definitions.
    entries = sorted((reg / "pipes" / "$records").glob("*.yaml"))
    publishers = sorted((reg / "publishers" / "$records").glob("*.yaml"))
    rep.check(bool(entries) and bool(publishers), "../registry has pipes/$records and publishers/$records",
              "no record files found; is the registry in the inGitDB layout?")
    for path in entries:
        one(path, "registry-entry")
        try:
            data = load_yaml(path.read_bytes())
            want = f"{data.get('publisher')}~2F{data.get('name')}.yaml"
            rep.check(path.name == want, f"../registry/{path.relative_to(reg)} file name is the tilde-v1 key", f"expected {want}")
        except DocError:
            pass
    for path in publishers:
        one(path, "registry-publisher")
    if (reg / "dist" / "index.json").is_file():
        one(reg / "dist" / "index.json", "registry-index")
    if (reg / "dist" / "facets.json").is_file():
        one(reg / "dist" / "facets.json", "registry-facets")
    nd = reg / "dist" / "index.ndjson"
    if nd.is_file():
        lines = [json.loads(l) for l in nd.read_text(encoding="utf-8").splitlines() if l.strip()]
        problems = [e for line in lines for e in schemas.errors("registry-index", line, "#/$defs/indexEntry")]
        rep.check(not problems, f"../registry/dist/index.ndjson ({len(lines)} lines)", problems)


def lock_integrity(manifest: Path) -> str:
    """Integrity of a package pipe per lock spec section 4 (length-prefixed)."""
    fm = load_yaml(split_manifest(manifest.read_text(encoding="utf-8"))[0])
    impl = fm.get("implementation") or {}
    files = {"OPENFLANGE.md"}
    if impl.get("path"):
        files.add(impl["path"])
    c0 = (impl.get("command") or [""])[0]
    if "/" in c0:
        files.add(c0)
    for ports in (fm.get("inputs") or {}, fm.get("outputs") or {}):
        for port in ports.values():
            if "path" in ((port or {}).get("schema") or {}):
                files.add(port["schema"]["path"])
    norm = sorted((re.sub(r"^(\./)+", "", f).encode("utf-8") for f in files))
    h = __import__("hashlib").sha256()
    for rel_path in norm:
        content = (manifest.parent / rel_path.decode("utf-8")).read_bytes()
        h.update(rel_path + b"\x00" + str(len(content)).encode("ascii") + b"\x00" + content)
    return "sha256-" + h.hexdigest()


def check_lock_example(rep: Report):
    manifest = ROOT / "examples" / "lock-integrity" / "OPENFLANGE.md"
    spec = ROOT / "specs" / "lock" / "v0.1.md"
    if not manifest.exists() or not spec.exists():
        rep.fail("examples/lock-integrity", "missing")
        return
    got = lock_integrity(manifest)
    rep.check(got in spec.read_text(encoding="utf-8"), "lock spec worked example hash matches examples/lock-integrity",
              f"computed {got}, which does not appear in specs/lock/v0.1.md")


def ndjson_problems(path: Path) -> list[str]:
    raw = path.read_bytes()
    out = []
    if raw and not raw.endswith(b"\n"):
        out.append(f"{path.name}: missing final newline")
    for n, line in enumerate(raw.decode("utf-8").split("\n")[:-1] if raw else [], 1):
        if line.strip() == "":
            out.append(f"{path.name}:{n}: blank line")
            continue
        try:
            json.loads(line)
        except json.JSONDecodeError as e:
            out.append(f"{path.name}:{n}: {e}")
    return out[:3]


# ----------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    rep = Report(verbose="-v" in argv or "--verbose" in argv)
    schemas = Schemas()

    rep.section("schemas")
    schemas.check_refs()
    for p in schemas.problems:
        rep.fail("schemas", p)
    for name in schemas.docs:
        if not any(p.startswith(name) for p in schemas.problems):
            rep.ok(f"schemas/{name}")

    rep.section("spec frontmatter")
    check_spec_frontmatter(rep)

    rep.section("spec structure and cross-references")
    check_spec_structure(rep)

    rep.section("tagged examples in documents")
    check_doc_examples(schemas, rep)

    rep.section("baseline examples")
    check_baseline(schemas, rep)

    check_lock_example(rep)

    ws = Workspace(schemas)
    rep.section("std manifests in specs/std/v0.1.md")
    rep.check(len(ws.std) == 28, f"{len(ws.std)} std pipe manifests extracted", "expected exactly 28 std manifests in the std spec")

    rep.section("conformance/manifests")
    check_conformance_manifests(schemas, rep)

    rep.section("conformance/pipelines")
    check_conformance_pipelines(ws, rep)

    rep.section("conformance/runs (static checks only; not executed)")
    check_conformance_runs(ws, rep)

    rep.section("sibling registry repository (when present)")
    check_sibling_registry(schemas, rep)

    return rep.finish()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
