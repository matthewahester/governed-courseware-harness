#!/usr/bin/env python3
"""build_handbook_reference — resolve the Handbook's CURATED reference into GENERATED locators.

The Handbook keeps two layers strictly apart (see ../README.md):

  * CURATED     — the explanation layer: `handbook/reference/handbook.entries.yml` (the
                  machine-readable spine: stable ids, governing records, principal symbols by
                  NAME, reads/writes/state effects, checks, fixtures, validators, alternate
                  paths, known limitations) and the prose under `handbook/behaviors/` and
                  `handbook/registers/`. Its BASIS is agent extraction from source, adversarially
                  verified; human review is not recorded. This tool never rewrites it.
  * GENERATED   — deterministic facts nobody writes by hand, produced HERE:
                  `handbook/reference/generated/locators.generated.yml` (every principal
                  symbol resolved to its current file:line via Python AST) and
                  `handbook/reference/source-basis.yml` (the per-entry source digest CAPTURED
                  as each entry's freshness basis).

This tool NEVER rewrites curated prose. It reads the curated entries, resolves the symbols
it names to real source locations, and records the digests of the sources each entry depends
on. `check_handbook_freshness.py` compares the live tree against the source-basis this tool
captures, so a source change surfaces as `review_required` on the affected entries rather than
silently leaving stale explanation looking current.

READ-ONLY BY DEFAULT. With no flag it validates the curated reference (every source locator
exists, every named symbol resolves) and prints a summary, writing nothing. `--emit` writes the
generated locators; `--capture` additionally (re)writes the source-basis: it CAPTURES the current
per-source digests as the freshness basis (a mechanical capture, not a human review or sign-off).
It builds nothing in the harness, resolves no run, and certifies no human-reserved decision.
"""
import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys

try:
    import yaml
except ImportError:  # pragma: no cover - yaml is a repo-wide dependency
    sys.stderr.write("PyYAML is required (the harness uses it throughout).\n")
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
HANDBOOK = os.path.dirname(HERE)
ROOT = os.path.dirname(HANDBOOK)

ENTRIES = os.path.join(HANDBOOK, "reference", "handbook.entries.yml")
GEN_DIR = os.path.join(HANDBOOK, "reference", "generated")
LOCATORS_OUT = os.path.join(GEN_DIR, "locators.generated.yml")
SOURCE_BASIS_OUT = os.path.join(HANDBOOK, "reference", "source-basis.yml")

ID_KINDS = {"behavior": "BEH-", "register": "REG-"}


def rp(rel):
    return os.path.join(ROOT, *rel.split("/"))


def _file_digest(p):
    """SHA-256 of one file's content, line-ending-NORMALIZED for text.

    Documentation freshness must not fire on an autocrlf LF<->CRLF flip: a checkout or a `git archive`
    can re-materialize byte-identical content with different endings (e.g. a cold export where core
    autocrlf produces CRLF), and that is not a meaningful change to the source a handbook entry
    describes. Text is normalized to LF before hashing; content carrying a NUL byte is treated as
    binary and hashed raw. This makes the basis and the freshness comparison deterministic across
    checkouts and environments.
    """
    with open(p, "rb") as f:
        b = f.read()
    if b"\x00" not in b:
        b = b.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(b).hexdigest()


def sha256_file(rel):
    """Digest a source locator (file or fixture directory), line-ending-normalized; None if missing.

    A locator may be a single file OR a directory (fixture corpora are directories). A directory
    digest covers the sorted set of (relative path, normalized file digest) under it, excluding
    __pycache__ — so adding, removing, or changing any fixture in the tree moves the digest and flags
    the entries that depend on it.
    """
    p = rp(rel)
    if os.path.isfile(p):
        return _file_digest(p)
    if os.path.isdir(p):
        h = hashlib.sha256()
        members = []
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                fp = os.path.join(dirpath, fn)
                members.append((os.path.relpath(fp, p).replace(os.sep, "/"), _file_digest(fp)))
        for relpath, digest in sorted(members):
            h.update(("%s\0%s\n" % (relpath, digest)).encode("utf-8"))
        return h.hexdigest()
    return None


def index_python_symbols(rel):
    """Map every def/class/module-or-class-level constant to its 1-based line.

    Registers both the bare name (`resolve`) and the dotted qualified name
    (`ExternalOperation.approve`); the dotted form disambiguates a method name that recurs
    across classes. On a name collision the first definition wins for the bare key, so an
    entry that needs the second must name it dotted.
    """
    with open(rp(rel), "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=rel)
    out = {}

    def record(name, lineno):
        out.setdefault(name, lineno)

    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                qual = prefix + child.name
                record(qual, child.lineno)
                record(child.name, child.lineno)
                walk(child, qual + ".")
            elif isinstance(child, ast.Assign):
                for tgt in child.targets:
                    if isinstance(tgt, ast.Name):
                        record(prefix + tgt.id, child.lineno)
                        record(tgt.id, child.lineno)
            elif isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
                record(prefix + child.target.id, child.lineno)
                record(child.target.id, child.lineno)

    walk(tree, "")
    return out


def load_entries():
    with open(ENTRIES, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


def validate(data):
    """Return (problems, resolved) where resolved maps entry id -> resolved locator facts."""
    problems = []
    resolved = {}
    py_cache = {}
    seen_ids = set()

    entries = data.get("entries") or []
    if not entries:
        problems.append("handbook.entries.yml declares no entries")

    for e in entries:
        eid = e.get("id")
        kind = e.get("kind")
        if not eid:
            problems.append("an entry is missing its id")
            continue
        if eid in seen_ids:
            problems.append("duplicate entry id: %s" % eid)
        seen_ids.add(eid)
        if kind not in ID_KINDS:
            problems.append("%s: kind must be one of %s" % (eid, sorted(ID_KINDS)))
        elif not eid.startswith(ID_KINDS[kind]):
            problems.append("%s: id must start with %r for kind %s" % (eid, ID_KINDS[kind], kind))

        doc = e.get("curated_doc")
        if not doc:
            problems.append("%s: no curated_doc pointer" % eid)
        elif not os.path.isfile(os.path.join(HANDBOOK, *doc.split("/"))):
            problems.append("%s: curated_doc does not exist: %s" % (eid, doc))

        locs = e.get("source_locators") or []
        if not locs:
            problems.append("%s: no source_locators (freshness cannot scope this entry)" % eid)
        per_source = {}
        for rel in locs:
            digest = sha256_file(rel)
            if digest is None:
                problems.append("%s: source_locator does not exist: %s" % (eid, rel))
            else:
                per_source[rel] = digest

        sym_out = []
        for sym in (e.get("principal_symbols") or []):
            name, sfile = sym.get("symbol"), sym.get("file")
            role = sym.get("role", "")
            if not name or not sfile:
                problems.append("%s: principal_symbol missing symbol/file" % eid)
                continue
            if sfile not in locs:
                problems.append("%s: principal_symbol %s names %s, which is not a source_locator"
                                % (eid, name, sfile))
            if not sfile.endswith(".py"):
                sym_out.append({"symbol": name, "file": sfile, "line": None,
                                "role": role, "note": "non-python; line resolution n/a"})
                continue
            if not os.path.isfile(rp(sfile)):
                problems.append("%s: principal_symbol file missing: %s" % (eid, sfile))
                continue
            if sfile not in py_cache:
                try:
                    py_cache[sfile] = index_python_symbols(sfile)
                except SyntaxError as ex:
                    problems.append("%s: could not parse %s (%s)" % (eid, sfile, ex))
                    py_cache[sfile] = {}
            line = py_cache[sfile].get(name)
            if line is None:
                problems.append("%s: symbol %s does not resolve in %s" % (eid, name, sfile))
            sym_out.append({"symbol": name, "file": sfile, "line": line, "role": role})

        source_set_digest = digest_source_set(per_source)
        resolved[eid] = {
            "id": eid,
            "kind": kind,
            "title": e.get("title", ""),
            "symbols": sym_out,
            "per_source": per_source,
            "source_set_digest": source_set_digest,
            "curated_digest": compute_curated_digest(e),
        }
    return problems, resolved


def digest_source_set(per_source):
    """A single digest over an entry's (path -> sha) set — the freshness comparison key."""
    lines = ["%s=%s" % (p, per_source[p]) for p in sorted(per_source)]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def compute_curated_digest(entry):
    """Digest an entry's CURATED content: its prose page (line-ending-normalized) + its full
    machine-readable entry (canonical JSON). The capture guard compares this across captures to tell
    'the explanation was updated' apart from 'a source drifted but the explanation was left unchanged'."""
    md_bytes = b""
    md_rel = entry.get("curated_doc")
    if md_rel:
        p = os.path.join(HANDBOOK, *md_rel.split("/"))
        if os.path.isfile(p):
            with open(p, "rb") as f:
                md_bytes = f.read()
            if b"\x00" not in md_bytes:
                md_bytes = md_bytes.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    entry_json = json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(md_bytes + b"\0" + entry_json).hexdigest()


def load_prior_basis():
    """The source-basis on disk as {id: entry}, or {} if none. Pre-guard entries simply lack a
    curated_digest, which capture_decision treats as a migration baseline."""
    if not os.path.isfile(SOURCE_BASIS_OUT):
        return {}
    with open(SOURCE_BASIS_OUT, "r", encoding="utf-8") as f:
        d = yaml.safe_load(f) or {}
    return {e["id"]: e for e in (d.get("entries") or []) if isinstance(e, dict) and e.get("id")}


def capture_decision(cur_src, cur_cur, prev, acceptance):
    """PURE capture-guard decision for ONE entry (also driven by --self-test).

    Returns (allowed, action, acceptance_block). --capture may (re)capture an entry's basis freely
    UNLESS a source it declares drifted while its curated page/entry did NOT change: re-capturing then
    would SILENTLY CLEAR a review_required entry, so it is REFUSED unless an explicit reasoned
    unchanged-content acceptance is supplied — which is recorded (method + reason), and never claims a
    human review unless one is actually asserted.
    """
    if prev is None:
        return (True, "captured_new", None)
    prev_src = prev.get("source_set_digest")
    prev_cur = prev.get("curated_digest")
    if cur_src == prev_src:
        # not drifted — nothing to clear. Carry a still-valid acceptance forward for the audit trail,
        # unless the curated content has since changed (a real re-explanation supersedes it).
        pa = prev.get("unchanged_content_acceptance")
        if pa and pa.get("over_source_set_digest") == cur_src and cur_cur == prev_cur:
            return (True, "captured_unchanged", pa)
        return (True, "captured_unchanged", None)
    if prev_cur is None:
        # pre-guard basis: no recorded curated_digest to compare, so a curated change cannot be
        # detected. Establish the baseline (loudly — main() prints this; it is not a silent clear).
        return (True, "captured_migration_baseline", None)
    if cur_cur != prev_cur:
        return (True, "captured_explanation_updated", None)
    if acceptance is not None:
        block = {
            "method": acceptance["method"],
            "reason": acceptance["reason"],
            "accepted_by": acceptance.get("accepted_by", "not recorded"),
            "human_review": bool(acceptance.get("human_review", False)),
            "over_source_set_digest": cur_src,
        }
        return (True, "captured_accepted_unchanged", block)
    return (False, "refused_drift_without_explanation_change", None)


def head_commit():
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                             capture_output=True, text=True)
        if out.returncode == 0:
            return out.stdout.strip()
    except OSError:
        pass
    return "unknown"


def yaml_dump(obj, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(obj)


def emit_locators(resolved):
    os.makedirs(GEN_DIR, exist_ok=True)
    header = (
        "# GENERATED by handbook/tools/build_handbook_reference.py --emit. DO NOT EDIT BY HAND.\n"
        "# Curated assertions live in ../handbook.entries.yml; this file only resolves the symbols\n"
        "# and source digests those assertions name. Regenerate after any source or entry change.\n"
    )
    body = {
        "generated_locators_version": "0.1",
        "note": "principal symbols resolved to file:line; per-source sha256 of each locator.",
        "entries": [
            {
                "id": r["id"],
                "kind": r["kind"],
                "title": r["title"],
                "source_set_digest": r["source_set_digest"],
                "symbols": r["symbols"],
                "sources": [{"path": p, "sha256": r["per_source"][p]} for p in sorted(r["per_source"])],
            }
            for r in [resolved[k] for k in sorted(resolved)]
        ],
    }
    yaml_dump(header + yaml.safe_dump(body, sort_keys=False, allow_unicode=True), LOCATORS_OUT)
    return LOCATORS_OUT


def plan_capture(resolved, prior, acceptances):
    """Apply the capture guard to every entry. Returns (out_entries, actions, refusals, unused_acc)
    WITHOUT writing anything. out_entries is the new basis body; refusals are entries that would be
    silently cleared."""
    out_entries, refusals, unused_acc = [], [], []
    actions = {}
    for k in sorted(resolved):
        r = resolved[k]
        cur_src, cur_cur = r["source_set_digest"], r["curated_digest"]
        allowed, action, block = capture_decision(cur_src, cur_cur, prior.get(k), acceptances.get(k))
        actions[k] = action
        if k in acceptances and action != "captured_accepted_unchanged":
            unused_acc.append(k)
        if not allowed:
            refusals.append(k)
            continue
        entry = {
            "id": k,
            "source_set_digest": cur_src,
            "curated_digest": cur_cur,
            "per_source": [{"path": p, "sha256": r["per_source"][p]} for p in sorted(r["per_source"])],
        }
        if block:
            entry["unchanged_content_acceptance"] = block
        out_entries.append(entry)
    return out_entries, actions, refusals, unused_acc


def emit_source_basis(out_entries):
    commit = head_commit()
    header = (
        "# GENERATED by handbook/tools/build_handbook_reference.py --capture. DO NOT EDIT BY HAND.\n"
        "# The FRESHNESS BASIS: per entry, the source digests it was captured against, PLUS a\n"
        "# curated_digest of its own explanation. Re-capture is a mechanical capture, not a human\n"
        "# review; the guard REFUSES to clear a drifted entry whose curated page/entry did not change\n"
        "# unless an explicit reasoned unchanged_content_acceptance is recorded. check_handbook_freshness.py\n"
        "# compares the live tree against per_source here.\n"
    )
    body = {"source_basis_version": "0.2", "basis_commit": commit, "entries": out_entries}
    yaml_dump(header + yaml.safe_dump(body, sort_keys=False, allow_unicode=True), SOURCE_BASIS_OUT)
    return SOURCE_BASIS_OUT, commit


def parse_acceptances(specs, accept_by, human_review):
    """Parse --accept-unchanged 'ID::METHOD::REASON' specs into {id: {...}}; returns (acc, errors)."""
    acc, errors = {}, []
    for spec in specs:
        parts = spec.split("::", 2)
        if len(parts) != 3 or not all(p.strip() for p in parts):
            errors.append("--accept-unchanged must be 'ID::METHOD::REASON' (got %r)" % spec)
            continue
        aid, method, reason = (p.strip() for p in parts)
        acc[aid] = {"method": method, "reason": reason,
                    "accepted_by": accept_by, "human_review": bool(human_review)}
    if human_review and (not accept_by or accept_by == "not recorded"):
        errors.append("--accept-human-review requires --accept-by to name the human who reviewed")
    return acc, errors


def self_test():
    """Prove the capture guard on synthetic inputs; touch no repository file."""
    fails = []

    def check(name, cond):
        print("  %-58s %s" % (name, "PASS" if cond else "FAIL"))
        if not cond:
            fails.append(name)

    def prev(src, cur, acc=None):
        d = {"source_set_digest": src, "curated_digest": cur}
        if acc:
            d["unchanged_content_acceptance"] = acc
        return d

    # 1. changed source + UNCHANGED explanation + no acceptance -> REFUSED (the silent-clear guard).
    allowed, action, _ = capture_decision("SRC2", "CUR1", prev("SRC1", "CUR1"), None)
    check("changed source + unchanged explanation + no acceptance -> refused",
          (not allowed) and action == "refused_drift_without_explanation_change")

    # 2. changed source + CHANGED explanation -> captured (no acceptance recorded).
    allowed, action, block = capture_decision("SRC2", "CUR2", prev("SRC1", "CUR1"), None)
    check("changed source + changed explanation -> captured",
          allowed and action == "captured_explanation_updated" and block is None)

    # 3. changed source + unchanged explanation + EXPLICIT no-semantic-impact acceptance -> captured,
    #    recording method + reason, and NOT claiming human review.
    acc = {"method": "no_semantic_impact", "reason": "the change does not affect what the entry documents",
           "accepted_by": "not recorded", "human_review": False}
    allowed, action, block = capture_decision("SRC2", "CUR1", prev("SRC1", "CUR1"), acc)
    check("explicit no-semantic-impact acceptance -> captured with recorded method+reason",
          allowed and action == "captured_accepted_unchanged" and block
          and block["method"] == "no_semantic_impact" and block["reason"].startswith("the change")
          and block["over_source_set_digest"] == "SRC2")
    check("acceptance does NOT claim human review unless recorded", block["human_review"] is False)

    # 3b. human review recorded True only when explicitly asserted.
    acch = {"method": "reviewed", "reason": "verified accurate", "accepted_by": "Matt Hester", "human_review": True}
    _, _, blockh = capture_decision("SRC2", "CUR1", prev("SRC1", "CUR1"), acch)
    check("human_review recorded True only when explicitly asserted",
          blockh["human_review"] is True and blockh["accepted_by"] == "Matt Hester")

    # 4. unchanged source -> captured (nothing to clear).
    allowed, action, _ = capture_decision("SRC1", "CUR1", prev("SRC1", "CUR1"), None)
    check("unchanged source -> captured (no-op)", allowed and action == "captured_unchanged")

    # 5. pre-guard basis (no curated_digest) + drifted -> migration baseline (allowed, announced).
    allowed, action, _ = capture_decision("SRC2", "CUR1", {"source_set_digest": "SRC1"}, None)
    check("drifted + no prior curated digest -> migration baseline",
          allowed and action == "captured_migration_baseline")

    # 6. new entry -> captured.
    allowed, action, _ = capture_decision("SRC1", "CUR1", None, None)
    check("new entry -> captured", allowed and action == "captured_new")

    # 7. deterministic decision (same inputs -> same output).
    r1 = capture_decision("SRC2", "CUR1", prev("SRC1", "CUR1"), None)
    r2 = capture_decision("SRC2", "CUR1", prev("SRC1", "CUR1"), None)
    check("capture_decision deterministic", r1 == r2)

    print("RESULT: %d FAILURE" % len(fails))
    print("VERDICT: %s" % ("OK (capture guard proven)" if not fails else "FAIL"))
    return 1 if fails else 0


def main(argv):
    ap = argparse.ArgumentParser(description="Resolve the Handbook's curated reference into generated locators (read-only by default).")
    ap.add_argument("--emit", action="store_true", help="write the generated locators file")
    ap.add_argument("--capture", action="store_true",
                    help="ALSO (re)write the source-basis: capture the current per-source digests as the "
                         "freshness basis (a mechanical capture, not a human review). GUARDED: refuses to "
                         "clear a drifted entry whose curated page/entry did not change.")
    ap.add_argument("--accept-unchanged", action="append", default=[], metavar="ID::METHOD::REASON",
                    help="allow --capture to clear a drifted entry whose curated content did NOT change, "
                         "recording the method and reason (repeatable; does not claim human review)")
    ap.add_argument("--accept-by", default="not recorded",
                    help="who supplied the unchanged-content acceptance(s) (provenance; default: not recorded)")
    ap.add_argument("--accept-human-review", action="store_true",
                    help="assert the acceptance(s) reflect an ACTUAL human review (requires --accept-by)")
    ap.add_argument("--self-test", action="store_true",
                    help="prove the capture guard on synthetic inputs; write nothing")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()

    data = load_entries()
    problems, resolved = validate(data)
    acceptances, acc_errors = parse_acceptances(a.accept_unchanged, a.accept_by, a.accept_human_review)
    problems += acc_errors
    pre_problems = list(problems)

    print("=== handbook reference build (curated -> generated) ===")
    print("root: %s" % ROOT)
    print("entries: %d" % len(resolved))
    for eid in sorted(resolved):
        r = resolved[eid]
        nsym = len(r["symbols"])
        unresolved = sum(1 for s in r["symbols"] if s["file"].endswith(".py") and s["line"] is None)
        print("  %-28s %-9s %2d source(s) %2d symbol(s)%s"
              % (eid, r["kind"], len(r["per_source"]), nsym,
                 (" %d UNRESOLVED" % unresolved) if unresolved else ""))

    wrote = []
    if pre_problems:
        print("\n--- problems ---")
        for p in pre_problems:
            print("  PROBLEM: %s" % p)
        print("\nRefusing to write generated files while the curated reference has problems.")
    else:
        if a.emit:
            wrote.append(emit_locators(resolved))
        if a.capture:
            prior = load_prior_basis()
            out_entries, actions, refusals, unused_acc = plan_capture(resolved, prior, acceptances)
            print("\n--- source-basis capture (guarded) ---")
            for k in sorted(actions):
                print("  %-28s %s" % (k, actions[k]))
            for k in unused_acc:
                print("  NOTE: acceptance supplied for %s but not needed (it is not a silent-clear case)" % k)
            if refusals:
                print("\n  REFUSED: capturing would SILENTLY CLEAR these review_required entr(y/ies) — a source")
                print("  each declares drifted, but its curated page/entry did not change and no acceptance was given:")
                for k in sorted(refusals):
                    print("    %s  ->  update its curated page/entry, or pass "
                          "--accept-unchanged \"%s::<method>::<reason>\"" % (k, k))
                print("  source-basis NOT written (fail closed).")
                problems.append("source-basis capture refused %d silent clear(s)" % len(refusals))
            else:
                path, commit = emit_source_basis(out_entries)
                wrote.append("%s (basis_commit=%s)" % (path, commit))

    for w in wrote:
        print("wrote: %s" % w)
    print("RESULT: %d PROBLEM" % len(problems))
    print("VERDICT: %s" % ("OK" if not problems else "FAIL"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
