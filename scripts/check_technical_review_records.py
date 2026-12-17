#!/usr/bin/env python3
"""check:technical_review_records: the records of the technical review of a change (PROPOSED candidate, 0.3.0).

Path modes, each reading only:
  --brief PATH                   one brief (contract:technical_review_brief) and the findings file it names
  --kit OUTPUT [--withheld W]    one kit folder (contract:technical_review_kit): its pins, KIT.yml and forms.json
  --return OUTPUT [--withheld W] one return (contract:technical_review_return) against its kit
  --ledger FOLDER                one findings ledger (contract:technical_review_ledger): every revision read
                                 strictly, each extending the one before it, and each finding's disposition
                                 computed again
  --self-test                    the committed fixtures: every positive record is clean, and every committed case
                                 produces EXACTLY its declared rule codes while its positive twin produces none
  --keep-worlds                  with --self-test: keep the worlds for inspection instead of discarding them

The rules live in scripts/_technical_review.py. This executable applies them and holds the case runner the focused
proof (scripts/validate_v3_technical_review.py) also drives. The self-test allocates one world through the
repository's scratch allocator (scripts/_scratch.py), off this repository, builds each case in a new folder inside
it, and discards it at the end (corrective CURR-TECHNICAL-REVIEW-V01-002); --keep-worlds keeps it. The path modes
write nothing, and an exception nobody foresaw ends in TOOL_EXCEPTION. Evidence, not certification: a clean
return is complete and well formed, which says nothing about whether its findings are right.
"""
import argparse
import hashlib
import io
import json
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import _scratch as scratch  # noqa: E402
import _technical_review as trv  # noqa: E402

ROOT = trv.ROOT
CHECK_ID = "check:technical_review_records"
FIXTURES = os.path.join(ROOT, "examples", "technical_review_fixtures")
CASES = os.path.join(FIXTURES, "cases", "cases.yml")
FIXTURE_SEED = "technical-review-fixture-seed-1"
OTHER_SEED = "technical-review-fixture-seed-2"
REPOSITORY_OUT = "_technical_review_case_output_never_written"
INPUTS = ("sets", "lists", "brief.yml", "brief.edits-only.yml", "earlier-return", "brief.references.yml",
          "references", "ledger")
# Each case world also holds a copy of the function's template of the mission file, at in/mission.template.md, and
# every build of the case uses that copy, so a case can change the template (mission CURR-TECHNICAL-REVIEW-V02-001).
# The copy is written as the build reads the template, with its line endings made LF (put_template), so that no case
# depends on the line endings a checkout gives (the mission's addendum 1).
TEMPLATE_IN_WORLD = "mission.template.md"


class CaseError(Exception):
    """The case itself is broken (an op that does not apply, a base build that refuses)."""


# =====================================================================================================
# worlds
# =====================================================================================================
def run_root(prefix="v3-trc-"):
    """One world for a run, allocated through scripts/_scratch.py (which refuses a root inside this repository
    or a synced mirror). The caller discards it, or keeps it with retain()."""
    root = str(scratch.new_scratch_dir(prefix))
    if trv.is_inside(root, ROOT):
        raise SystemExit("REFUSED: the scratch root lies inside the repository")
    return root


def end_run(root, keep):
    """Discard a run's world through scripts/_scratch.py, or keep it for inspection. Returns the line to print;
    a world that will not go is reported, not hidden."""
    if keep:
        scratch.retain(root)
        return "worlds kept for inspection under %s" % trv.ascii_text(root)
    if scratch.discard(root):
        return "worlds discarded through scripts/_scratch.py"
    return "worlds NOT discarded: %s still stands (scripts/_scratch.py retries it at exit)" % trv.ascii_text(root)


def _copy_tree(src, dst, omit):
    """Copy src to dst file by file, leaving out each path in omit (paths relative to dst's world)."""
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames.sort()
        rel_dir = os.path.relpath(dirpath, src)
        target_dir = dst if rel_dir == "." else os.path.join(dst, rel_dir)
        os.makedirs(target_dir, exist_ok=True)
        for name in sorted(filenames):
            target = os.path.join(target_dir, name)
            if os.path.normcase(os.path.abspath(target)) in omit:
                continue
            shutil.copyfile(os.path.join(dirpath, name), target)


def put_template(source, target):
    """Write a case world's copy of the mission file's template as the build reads it (trv.read_template: the text
    with its line endings made LF), so that no case depends on the line endings a checkout gives. A checkout with
    core.autocrlf=true and no line-ending rule wrote the template with CRLF, and the ops of TRC112 and TRC115, which
    look for LF line breaks, then stood 0 times (addendum 1 to mission CURR-TECHNICAL-REVIEW-V02-001). A template the
    build cannot read is a broken case."""
    text, _digest, problems = trv.read_template(source)
    if problems:
        raise CaseError("the template %s cannot be read: %s" % (trv.ascii_text(source), problems[0][1]))
    with open(target, "wb") as fh:
        fh.write(text.encode("utf-8"))


def _load(path):
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8")
    return json.loads(text) if path.endswith(".json") else yaml.safe_load(text)


def _save(path, value, ascii_only=False):
    if path.endswith(".json"):
        data = (json.dumps(value, indent=1, ensure_ascii=ascii_only) + "\n").encode("utf-8")
    else:
        data = yaml.safe_dump(value, sort_keys=False, allow_unicode=True, width=4096).encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)


def _walk_to(value, key):
    for k in key[:-1]:
        value = value[k]
    return value


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _make_link(link, target):
    """A link at `link` to the folder `target`: a symbolic link, or a junction where symbolic links are refused."""
    try:
        os.symlink(target, link, target_is_directory=True)
        return
    except (OSError, NotImplementedError):
        pass
    import _winapi  # noqa: PLC0415  (Windows only: a junction needs no privilege)
    _winapi.CreateJunction(target, link)


def apply_op(world, op):
    name = op["op"]
    path = os.path.join(world, *op["path"].split("/")) if op.get("path") else None
    if name == "omit":
        return
    if name == "replace":
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8")
        if text.count(op["old"]) != 1:
            raise CaseError("replace: %r stands %d times in %s" % (op["old"], text.count(op["old"]), op["path"]))
        with open(path, "wb") as fh:
            fh.write(text.replace(op["old"], op["new"]).encode("utf-8"))
    elif name == "write":
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(op["text"].encode("utf-8"))
    elif name == "write_bytes":
        # bytes given in hexadecimal, such as bytes that UTF-8 cannot hold (mission CURR-TECHNICAL-REVIEW-V03-001)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(bytes.fromhex(op["hex"]))
    elif name == "mkdir":
        os.makedirs(path)
    elif name in ("set", "delete_key", "append", "append_copy", "surrogate", "rewrite_texts", "set_digest"):
        value = _load(path)
        key = op.get("key") or []
        ascii_only = False
        if name == "set":
            _walk_to(value, key)[key[-1]] = op["value"]
        elif name == "delete_key":
            del _walk_to(value, key)[key[-1]]
        elif name == "append":
            (value if not key else _walk_to(value, key)[key[-1]]).append(op["value"])
        elif name == "append_copy":
            lst = value if not key else _walk_to(value, key)[key[-1]]
            row = json.loads(json.dumps(lst[op["index"]]))
            row.update(op.get("with") or {})
            lst.append(row)
        elif name == "surrogate":
            holder = _walk_to(value, key)
            holder[key[-1]] = holder[key[-1]] + chr(0xD800)
            ascii_only = True
        elif name == "rewrite_texts":
            lst = value if not key else _walk_to(value, key)[key[-1]]
            for row in lst:
                row[op["field"]] = row[op["field"]] + op["suffix"]
        elif name == "set_digest":
            _walk_to(value, key)[key[-1]] = _sha_file(os.path.join(world, *op["of"].split("/")))
        _save(path, value, ascii_only)
    elif name == "rehash":
        if path.endswith(".sha256"):
            root = os.path.join(world, *op["root"].split("/"))
            lines = []
            with open(path, "rb") as fh:
                for line in fh.read().decode("utf-8").split("\n"):
                    if line:
                        _h, rel = line.split(" *", 1)
                        lines.append("%s *%s\n" % (_sha_file(os.path.join(root, *rel.split("/"))), rel))
            with open(path, "wb") as fh:
                fh.write("".join(lines).encode("utf-8"))
        else:
            rec = _load(path)
            base = os.path.dirname(path)
            for e in rec["pages"] + rec["assets"]:
                full = os.path.join(base, *e["source"].split("/"))
                if os.path.isfile(full):
                    e["sha256"] = _sha_file(full)
            _save(path, rec)
    elif name == "remanifest":
        names = sorted(n for n in os.listdir(path) if n != "manifest.json" and os.path.isfile(os.path.join(path, n)))
        rows = [{"name": n, "bytes": os.path.getsize(os.path.join(path, n)),
                 "sha256": _sha_file(os.path.join(path, n))} for n in names]
        with open(os.path.join(path, "manifest.json"), "wb") as fh:
            fh.write((json.dumps(rows, indent=1) + "\n").encode("utf-8"))
    elif name == "repin":
        pins = []
        for dirpath, _dirs, filenames in os.walk(path):
            for f in filenames:
                rel = os.path.relpath(os.path.join(dirpath, f), path).replace("\\", "/")
                if rel != "PINS.sha256":
                    pins.append("%s *%s\n" % (_sha_file(os.path.join(dirpath, f)), rel))
        with open(os.path.join(path, "PINS.sha256"), "wb") as fh:
            fh.write("".join(sorted(pins, key=lambda s: s.split(" *", 1)[1])).encode("utf-8"))
    elif name == "reverse_lines":
        with open(path, "rb") as fh:
            lines = [ln for ln in fh.read().decode("utf-8").split("\n") if ln]
        with open(path, "wb") as fh:
            fh.write(("\n".join(reversed(lines)) + "\n").encode("utf-8"))
    elif name == "link":
        _make_link(path, os.path.join(world, *op["target"].split("/")))
    elif name == "link_file":
        # a symbolic link to a file; no junction exists for a file, so a machine that can make no symbolic link
        # fails this op rather than skipping it (as the folder link case does where neither can be made)
        os.symlink(os.path.join(world, *op["target"].split("/")), path)
    elif name == "copy_file":
        os.makedirs(os.path.dirname(path), exist_ok=True)
        shutil.copyfile(os.path.join(world, *op["source"].split("/")), path)
    elif name == "nest":
        # open*depth + close*depth, between prefix and suffix: the whole file, or in place of `old`
        nested = op.get("prefix", "") + op.get("open", "[") * op["depth"] + op.get("close", "]") * op["depth"] \
            + op.get("suffix", "")
        if op.get("old") is None:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(nested.encode("utf-8"))
        else:
            with open(path, "rb") as fh:
                text = fh.read().decode("utf-8")
            if text.count(op["old"]) != 1:
                raise CaseError("nest: %r stands %d times in %s" % (op["old"], text.count(op["old"]), op["path"]))
            with open(path, "wb") as fh:
                fh.write(text.replace(op["old"], nested).encode("utf-8"))
    elif name == "long_line":
        # a digest-list line naming a path of `length` characters (review point R3: a path longer than the system
        # allows); the twin gives a length the system can take
        with open(path, "ab") as fh:
            fh.write(("0" * 64 + " *" + "a" * op["length"] + "\n").encode("ascii"))
    elif name == "copy_line":
        # a copy of the one line that ends with `match`, with `from` replaced by `to`, appended
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8")
        hits = [ln for ln in text.split("\n") if ln.endswith(op["match"])]
        if len(hits) != 1:
            raise CaseError("copy_line: %d lines end with %r in %s" % (len(hits), op["match"], op["path"]))
        with open(path, "wb") as fh:
            fh.write((text + ("" if text.endswith("\n") else "\n") + hits[0].replace(op["from"], op["to"]) + "\n")
                     .encode("utf-8"))
    else:
        raise CaseError("unknown op %r" % name)


def _phase(op):
    """Ops on the copy of the built output (`c/`) or on the withheld folder (`wh/`) run after the build."""
    return "post" if (op.get("path") or "").startswith(("c/", "wh/", "k1/", "k2/", "k1b/", "L/", "L-out/")) else "pre"


def _omits(world, ops, phase):
    return {os.path.normcase(os.path.abspath(os.path.join(world, *op["path"].split("/"))))
            for op in ops if op["op"] == "omit" and _phase(op) == phase}


def _spec(world, form, side, root_override):
    if form == "bundle":
        return trv.SetSpec("bundle_record", os.path.join(world, "in", "sets", "bundle.%s.yml" % side))
    root = os.path.join(world, *(root_override or "in/sets/%s" % side).split("/"))
    return trv.SetSpec("digest_list", os.path.join(world, "in", "lists", "%s.sha256" % side), root)


def _seed(case):
    s = case.get("seed", "default")
    if s == "default":
        return FIXTURE_SEED if case.get("brief", "brief.yml") == "brief.yml" else None
    return {"fixture": FIXTURE_SEED, "other": OTHER_SEED, None: None}[s]


def _out_path(world, value, case_id):
    if value == "repository":
        return os.path.join(ROOT, REPOSITORY_OUT + "-" + case_id)
    return os.path.join(world, *value.split("/"))


def run_variant(case, world, template_source=None):
    """Build one case world and return the rule codes its stage produces. The world's copy of the template is made
    from `template_source`, the function's own template when None."""
    ops = case.get("ops") or []
    os.makedirs(os.path.join(world, "in"))
    omit = _omits(world, ops, "pre")
    for name in INPUTS:
        src = os.path.join(FIXTURES, name)
        dst = os.path.join(world, "in", name)
        if os.path.isdir(src):
            _copy_tree(src, dst, omit)
        elif os.path.normcase(os.path.abspath(dst)) not in omit:
            shutil.copyfile(src, dst)
    template = os.path.join(world, "in", TEMPLATE_IN_WORLD)
    put_template(template_source or trv.MISSION_TEMPLATE, template)
    for op in ops:
        if _phase(op) == "pre":
            apply_op(world, op)
    stage = case["stage"]
    if stage == "ledger":
        return run_ledger_stage(case, world, template)
    brief = os.path.join(world, "in", case.get("brief", "brief.yml"))
    if stage == "brief":
        return trv.codes_of(trv.check_brief_file(brief)[1])
    if stage == "command":
        return run_command(["check-brief", "--brief", brief], case.get("inject"))
    form = case.get("form", "bundle")
    earlier = _spec(world, form, "earlier", case.get("earlier_root"))
    later = _spec(world, form, "later", case.get("later_root"))
    out = _out_path(world, case.get("out", "b"), case["id"])
    withheld = _out_path(world, case.get("withheld", "wh"), case["id"])
    if stage == "build":
        b = trv.build(brief, earlier, later, out, withheld, seed=_seed(case), check_only=bool(case.get("check_only")),
                      template=template)
        return trv.codes_of(b.problems)
    if stage == "proof":
        b = trv.prepare(brief, earlier, later, out, withheld, seed=_seed(case), template=template)
        if b.stage != "ready":
            raise CaseError("the base build stopped at %s: %s" % (b.stage, b.problems[:2]))
        return trv.codes_of(tamper_and_prove(b, case.get("tamper") or {"name": "none"}))
    b = trv.build(brief, earlier, later, out, withheld, seed=_seed(case), template=template)
    if b.stage != "ready":
        raise CaseError("the base build stopped at %s: %s" % (b.stage, b.problems[:2]))
    c = os.path.join(world, "c")
    post_omit = _omits(world, ops, "post")
    _copy_tree(out, c, post_omit)
    if case.get("return", "fixture") == "fixture":
        _copy_tree(os.path.join(FIXTURES, "return"), os.path.join(c, "return"), post_omit)
    for op in ops:
        if _phase(op) == "post":
            apply_op(world, op)
    if stage == "kit":
        return trv.codes_of(trv.check_kit(c, withheld if case.get("use_withheld", True) else None)[0])
    if stage == "return":
        return trv.codes_of(trv.check_return(c, withheld if case.get("use_withheld", True) else None)[0])
    if stage == "compare":
        problems, _report = trv.compare_codings(
            os.path.join(FIXTURES, "return", "levels.json"), os.path.join(out, "kit", "coding_items.json"),
            os.path.join(c, "return", "levels.json"), os.path.join(c, "kit", "coding_items.json"),
            case.get("split_at", "analyze"))
        return trv.codes_of(problems)
    raise CaseError("unknown stage %r" % stage)


INJECTED_FAULT = "a fault the case injects, standing for an exception nobody foresaw"


def run_command(argv, inject=None):
    """The rule codes one command of technical_review_cli.py prints, run in-process. With `inject`, the named
    function of the rules raises RuntimeError for the length of the run, so the command's last line is what
    answers; the function is put back afterwards."""
    import technical_review_cli as cli  # noqa: PLC0415  (imported here: the CLI imports the rules, not this file)
    original = getattr(trv, inject) if inject else None

    def broken(*_args, **_kwargs):
        raise RuntimeError(INJECTED_FAULT)
    if inject:
        setattr(trv, inject, broken)
    try:
        buf = io.StringIO()
        rc = cli.main(argv, stream=buf)
    finally:
        if inject:
            setattr(trv, inject, original)
    codes = sorted({p["code"] for p in json.loads(buf.getvalue())["problems"]})
    if rc != (1 if codes else 0):
        raise CaseError("the command exited %d with the codes %s" % (rc, codes))
    return codes


def tamper_and_prove(b, tamper):
    """Run the build's own proofs on a deliberately damaged copy of what it computed."""
    name = tamper.get("name", "none")
    edits = [dict(e) for e in b.edits]
    items = [dict(i) for i in b.items]
    sections = [dict(s) for s in b.sections]
    text = b.requests
    of_path = [e for e in edits if e["path"] == tamper.get("path")]
    if name == "edit_drop_last":
        edits.remove(of_path[-1])
    elif name == "edit_duplicate":
        edits.insert(edits.index(of_path[0]) + 1, dict(of_path[0]))
    elif name == "edit_drop_file":
        edits = [e for e in edits if e["path"] != tamper["path"]]
    elif name == "edit_shift":
        target = next(e for e in of_path if e["earlier_lines"])
        target["earlier_line"] += 1
    elif name == "item_shift":
        next(i for i in items if i["item_id"] == tamper["item_id"])["line"] += 1
    elif name == "render_drop":
        words = next(w for eid, w in trv.brief_words(b.brief) if eid == tamper["entry"])
        text = text.replace('"%s"' % words, '"%s"' % words[:-1])
    elif name != "none":
        raise CaseError("unknown tamper %r" % name)
    kit_text = {k: v.decode("utf-8") for k, v in b.kit.items() if trv.is_text(v)}
    problems = []
    if name.startswith("edit_") or name == "none":
        problems += trv.prove_edits(b.earlier.files, b.later.files, edits)
    if name.startswith("item_") or name == "none":
        problems += trv.prove_places(kit_text, items, sections)
    if name.startswith("render_") or name == "none":
        problems += trv.prove_render(b.brief, text)
    return problems


def load_cases(path=CASES):
    with open(path, "rb") as fh:
        doc = yaml.safe_load(fh.read().decode("utf-8"))
    return doc["cases"]


def run_case(case, root, template_source=None):
    """(negative codes, twin codes, messages): the case and its positive twin, each in its own new world, each
    world's copy of the template made from `template_source` (the function's own when None)."""
    neg = run_variant(case, os.path.join(root, case["id"] + "-n"), template_source)
    twin_case = dict(case)
    twin_case.update({k: v for k, v in (case.get("twin") or {}).items()})
    if "ops" not in (case.get("twin") or {}):
        twin_case["ops"] = []
    if "tamper" not in (case.get("twin") or {}):
        twin_case["tamper"] = {"name": "none"}
    for key in ("step_changes", "extra_steps", "ledger_exists"):   # the ledger stage's faults, like the ops
        if key not in (case.get("twin") or {}):
            twin_case[key] = None
    twin = run_variant(twin_case, os.path.join(root, case["id"] + "-p"), template_source)
    return neg, twin


def case_verdict(case, neg, twin):
    want = sorted(case["expect"])
    ok = neg == want and twin == []
    detail = "negative %s (want %s); twin %s" % (neg or "clean", want, twin or "clean")
    return ok, detail


# =====================================================================================================
# the ledger stage (mission CURR-TECHNICAL-REVIEW-V02-001): two made-up reviews and the ledger's commands
# =====================================================================================================
LEDGER_ID = "trl-syn-1010-fixture"
LEDGER_DECIDER = "A. Instructor"
LEDGER_RECORDED_BY = "the orchestrating session of the fixture"
LEDGER_RECORDED_ON = "2026-01-10"


def ledger_steps():
    """The fixture's ledger script, in order: start; the first review's return (F-001 to F-005); three of the
    made-up instructor's decisions; the change for F-001 and F-002; the second review's return (G-001) and its
    recheck of F-001 (resolved) and F-002 (partly resolved); a recommendation; the decision list; the carry."""
    rec = "in/ledger/decisions.md"
    answer = {"cmd": "answer", "said_by": LEDGER_DECIDER, "said_on": "2026-01-05", "record": rec, "reading": None}
    return [
        {"cmd": "start", "subject": "The made-up course SYN 1010, its first revision (the ledger's fixture)"},
        {"cmd": "add_return", "kit": "k1", "date": "2026-01-04"},
        dict(answer, findings=["F-001", "F-002"], words="make both corrections in unit 1", place="item 1",
             answered="correct F-001 and F-002 as proposed", answered_place="item 1", disposition="selected"),
        dict(answer, findings=["F-003"], words="leave unit 3 alone", place="item 2",
             answered="leave unit 3 as it is, the numbers are right", answered_place="item 2", disposition="rejected"),
        dict(answer, findings=["F-004"], words="close it, no second look", place="item 3",
             answered="close the finding on unit 2 without a second review", answered_place="item 3",
             disposition="closed_without_recheck"),
        {"cmd": "change", "findings": ["F-001", "F-002"], "changes": ["in/sets/bundle.later.yml"], "date": "2026-01-06"},
        {"cmd": "add_return", "kit": "k2", "date": "2026-01-08"},
        {"cmd": "recheck", "kit": "k2", "date": "2026-01-08"},
        {"cmd": "recommend", "findings": ["G-001"], "text": "Keep the wording; the made-up finding judges nothing.",
         "date": "2026-01-09"},
        {"cmd": "decisions", "write": "L-out/DECISIONS.md"},
        {"cmd": "carry", "write": "L-out/carry.json"},
    ]


SECOND_BRIEF = "ledger/brief.second.yml"


def build_ledger_kits(world, template, extra_kit=None):
    """The two made-up reviews' kits, each with its return: k1, the first review (brief ledger/brief.first.yml, the
    earlier set against itself, return ledger/return-first/), and k2, the second (ledger/brief.second.yml and the two
    bundle records, the good return). Since mission CURR-TECHNICAL-REVIEW-V03-001 (R1), k2's brief carries
    ledger/carry-second.json, which is what the ledger's carry writes for F-001 and F-002 once their change is linked
    (TRV118 shows it byte for byte), so that its recheck is taken; at 0.2.0 it was brief.yml, which carries the same
    ids from earlier-return/ in other forms. `extra_kit`, a case's {name, brief}: one more kit like k2, from that
    brief of in/, with the good return. Raises CaseError if a build stops."""
    i = os.path.join(world, "in")
    early = trv.SetSpec("digest_list", os.path.join(i, "lists", "earlier.sha256"), os.path.join(i, "sets", "earlier"))
    k1 = trv.build(os.path.join(i, "ledger", "brief.first.yml"), early, early, os.path.join(world, "k1"),
                   os.path.join(world, "k1-wh"), template=template)
    second = [("k2", SECOND_BRIEF)] + ([(extra_kit["name"], extra_kit["brief"])] if extra_kit else [])
    built = [("k1", k1)]
    for name, brief in second:
        built.append((name, trv.build(os.path.join(i, *brief.split("/")),
                                      trv.SetSpec("bundle_record", os.path.join(i, "sets", "bundle.earlier.yml")),
                                      trv.SetSpec("bundle_record", os.path.join(i, "sets", "bundle.later.yml")),
                                      os.path.join(world, name), os.path.join(world, name + "-wh"), seed=FIXTURE_SEED,
                                      template=template)))
    for name, b in built:
        if b.stage != "ready":
            raise CaseError("the ledger's kit %s stopped at %s: %s" % (name, b.stage, b.problems[:2]))
    _copy_tree(os.path.join(FIXTURES, "ledger", "return-first"), os.path.join(world, "k1", "return"), set())
    for name, _brief in second:
        _copy_tree(os.path.join(FIXTURES, "return"), os.path.join(world, name, "return"), set())
    os.makedirs(os.path.join(world, "L-out"))


def run_ledger_step(world, step):
    """(problems, result) of one step of the ledger script, through the module's commands."""
    w = lambda rel: os.path.join(world, *rel.split("/"))  # noqa: E731
    led = w("L")
    who, when = LEDGER_RECORDED_BY, LEDGER_RECORDED_ON
    c = step["cmd"]
    if c == "start":
        return trv.ledger_start(led, step.get("ledger_id", LEDGER_ID), step["subject"], step.get("decider", LEDGER_DECIDER),
                                who, when)
    if c in ("add_return", "recheck"):
        fn = trv.ledger_add_return if c == "add_return" else trv.ledger_recheck
        return fn(led, w(step["kit"]), w(step["kit"] + "-wh") if os.path.isdir(w(step["kit"] + "-wh")) else None,
                  step["date"], who, when)
    if c == "answer":
        return trv.ledger_human_answer(led, step["findings"], step["words"], step["said_by"], step["said_on"],
                                       w(step["record"]), step["place"], step["answered"],
                                       w(step["answered_record"]) if step.get("answered_record") else None,
                                       step["answered_place"], step["disposition"], step.get("reading"), who, when)
    if c == "change":
        return trv.ledger_link_change(led, step["findings"], [w(x) for x in step["changes"]], step["date"], who, when)
    if c == "recommend":
        return trv.ledger_recommend(led, step["findings"], step["text"], step["date"], who, when)
    if c == "decisions":
        return trv.ledger_decisions(led, w(step["write"]))
    if c == "carry":
        return trv.ledger_carry(led, w(step["write"]), step.get("findings"))
    if c == "check":
        return trv.check_ledger(led)
    if c == "op":
        # an op of the case run between two steps of the script (mission CURR-TECHNICAL-REVIEW-V03-001), such as
        # a revision rewritten before the next command reads the ledger
        apply_op(world, step["op"])
        return [], {}
    if c == "own_find":
        # R6: a find of the change's writer or of the orchestrating session; the set's digest is computed from its
        # record unless the step gives one
        s = dict(OWN_FIND_STEP, **step)
        spec = (trv.SetSpec("bundle_record", w(s["set_bundle"])) if s.get("set_bundle") else
                trv.SetSpec("digest_list", w(s["set_list"]), w(s["set_root"])))
        sha = s.get("set_sha256") or (_sha_file(spec.record) if os.path.isfile(spec.record) else "0" * 64)
        return trv.ledger_own_find(led, w(s["find"]), s["role"], s["by"], s["on"], s.get("label"), w(s["record"]),
                                   s["place"], spec, sha, who, when)
    raise CaseError("unknown ledger step %r" % c)


# The step that enters the made-up find of the change's writer (R6), which the ledger's cases put into the script with
# extra_steps; a step that gives only `cmd: own_find` takes every field from here.
OWN_FIND_STEP = {"cmd": "own_find", "find": "in/ledger/own-find.json", "role": "change_writer",
                 "by": "the made-up writer of the change", "on": "2026-01-07", "label": "W1",
                 "record": "in/ledger/own-finds.md", "place": "item 1", "set_bundle": "in/sets/bundle.later.yml"}


def ledger_script(case):
    steps = [dict(s) for s in ledger_steps()]
    for index, changes in sorted((case.get("step_changes") or {}).items(), key=lambda kv: -int(kv[0])):
        steps[int(index)].update(changes)
    for extra in sorted(case.get("extra_steps") or [], key=lambda x: -x["after"]):
        steps.insert(extra["after"] + 1, dict(extra["step"]))
    return steps


def run_ledger_stage(case, world, template):
    """The rule codes of the ledger stage: the first step that ends in a problem, or, when every step is clean,
    the check of the ledger after the case's ops on L/ (the ledger folder) have run."""
    build_ledger_kits(world, template, case.get("extra_kit"))
    ops = case.get("ops") or []
    if case.get("copy_kit"):
        _copy_tree(os.path.join(world, case["copy_kit"]["from"]), os.path.join(world, case["copy_kit"]["to"]), set())
    for op in ops:
        if not op["path"].startswith(("in/", "L/")):
            apply_op(world, op)
    if case.get("ledger_exists"):
        os.makedirs(os.path.join(world, "L"))
    for step in ledger_script(case):
        problems, _result = run_ledger_step(world, step)
        if problems:
            return trv.codes_of(problems)
    for op in ops:
        if op["path"].startswith("L/"):
            apply_op(world, op)
    return trv.codes_of(trv.check_ledger(os.path.join(world, "L"))[0])


# =====================================================================================================
# the positive records
# =====================================================================================================
def positive_records(root):
    """[(label, problems)] for the committed records: the three briefs, both forms of the build, the build with
    reference records, and the good return."""
    out = []
    for name in ("brief.yml", "brief.edits-only.yml", "brief.references.yml"):
        out.append(("brief %s" % name, trv.check_brief_file(os.path.join(FIXTURES, name))[1]))
    sets = os.path.join(FIXTURES, "sets")
    lists = os.path.join(FIXTURES, "lists")
    b = trv.build(os.path.join(FIXTURES, "brief.yml"),
                  trv.SetSpec("bundle_record", os.path.join(sets, "bundle.earlier.yml")),
                  trv.SetSpec("bundle_record", os.path.join(sets, "bundle.later.yml")),
                  os.path.join(root, "bundle-out"), os.path.join(root, "bundle-wh"), seed=FIXTURE_SEED)
    out.append(("the build from the two bundle records", b.problems))
    c = trv.build(os.path.join(FIXTURES, "brief.edits-only.yml"),
                  trv.SetSpec("digest_list", os.path.join(lists, "earlier.sha256"), os.path.join(sets, "earlier")),
                  trv.SetSpec("digest_list", os.path.join(lists, "later.sha256"), os.path.join(sets, "later")),
                  os.path.join(root, "list-out"), os.path.join(root, "list-wh"))
    out.append(("the build from the two digest lists", c.problems))
    d = trv.build(os.path.join(FIXTURES, "brief.references.yml"),
                  trv.SetSpec("bundle_record", os.path.join(sets, "bundle.earlier.yml")),
                  trv.SetSpec("bundle_record", os.path.join(sets, "bundle.later.yml")),
                  os.path.join(root, "references-out"), os.path.join(root, "references-wh"))
    out.append(("the build with two reference records (grammar 0.2.0)", d.problems))
    if b.stage == "ready":
        _copy_tree(os.path.join(FIXTURES, "return"), os.path.join(root, "bundle-out", "return"), set())
        out.append(("the good return", trv.check_return(os.path.join(root, "bundle-out"),
                                                        os.path.join(root, "bundle-wh"))[0]))
    return out


def self_test(keep=False):
    root = run_root()
    errors = 0
    print("%s --self-test (worlds under %s, %s at the end)" % (
        CHECK_ID, trv.ascii_text(root), "kept" if keep else "discarded through scripts/_scratch.py"))
    for label, problems in positive_records(os.path.join(root, "positive")):
        ok = not problems
        errors += not ok
        print("  %-4s positive  %s%s" % ("ok" if ok else "FAIL", label,
                                         "" if ok else ": %s" % trv.ascii_text(problems[:3])))
    cases = load_cases()
    covered = set()
    for case in cases:
        try:
            neg, twin = run_case(case, root)
            ok, detail = case_verdict(case, neg, twin)
        except (CaseError, KeyError, OSError, ValueError) as exc:
            ok, detail = False, "case error: %s" % exc
        if ok:
            covered.update(case["expect"])
        errors += not ok
        print("  %-4s %s %s: %s" % ("ok" if ok else "FAIL", case["id"], case.get("code") or "-",
                                    trv.ascii_text(detail if not ok else case["title"])))
    missing = sorted(set(trv.CODES) - covered)
    if missing:
        errors += 1
        print("  FAIL every rule code has a passing negative case: missing %s" % missing)
    else:
        print("  ok   every one of the %d rule codes has a passing negative case with a clean twin" % len(trv.CODES))
    print("  %s" % end_run(root, keep))
    print("RESULT: %d ERROR" % errors)
    print("self-test: %s" % ("OK" if not errors else "FAIL"))
    return 1 if errors else 0


def _print(stream, problems, extra=None, covered=None):
    payload = {"check": CHECK_ID, "verdict": "OK" if not problems else "PROBLEMS",
               "problems": [{"code": c, "message": trv.ascii_text(m)} for c, m in problems]}
    if covered is not None:
        payload["covered"] = covered
    if extra is not None:
        payload["summary"] = extra
    stream.write(json.dumps(payload, indent=1, ensure_ascii=True) + "\n")
    stream.write("RESULT: %d ERROR\n" % len(problems))
    return 1 if problems else 0


def _path_mode(a, stream):
    if a.brief:
        return _print(stream, trv.check_brief_file(a.brief)[1])
    if a.ledger:
        problems, summary = trv.check_ledger(a.ledger)
        return _print(stream, problems, summary)
    covered = {}
    if a.kit:
        return _print(stream, trv.check_kit(a.kit, a.withheld, covered)[0], covered=covered)
    problems, summary = trv.check_return(a.return_, a.withheld, covered)
    return _print(stream, problems, summary, covered=covered)


def main(argv=None, stream=None):
    stream = stream or sys.stdout
    ap = argparse.ArgumentParser(description="check:technical_review_records (proposed candidate)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--self-test", action="store_true")
    g.add_argument("--brief")
    g.add_argument("--kit")
    g.add_argument("--return", dest="return_")
    g.add_argument("--ledger")
    ap.add_argument("--withheld", default=None)
    ap.add_argument("--keep-worlds", action="store_true", help="with --self-test, keep the worlds for inspection")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test(keep=a.keep_worlds)
    try:
        return _path_mode(a, stream)
    except Exception as exc:  # noqa: BLE001  (the last line: an exception nobody foresaw ends in a rule code)
        return _print(stream, [trv.unforeseen(exc)])


if __name__ == "__main__":
    sys.exit(main())
