#!/usr/bin/env python3
"""validate_v3_technical_review: the focused synthetic proof of the technical review of a change (PROPOSED
candidate, version 0.3.0; docs/technical-review-model.md).

It runs, over examples/technical_review_fixtures/ and worlds it builds itself:
  * every committed case of check:technical_review_records (one negative case per rule code, each with a positive
    twin that differs only in the fault), and the committed positive records;
  * its own cases (TRV): the edit rule on LF, CRLF and a missing final newline, insertions, deletions, neighbors,
    rewrites and blank lines; files added, removed and binary files replaced; every stated place found again by
    reading the kit; the brief rendered verbatim; the four statuses, the coding rule and the D1 regression; a
    coding list with no trace of the version, the seed, and the key; the kit's layout, determinism, check-only
    mode, and no time or machine path in it; the good return and its summary; the comparison of two codings; the
    command line; the registration lines;
  * the corrective's cases (CURR-TECHNICAL-REVIEW-V01-002): a difference that cannot be seen, named in both
    renderings; what a check covered; the comparison's accounting of every entry and its independence of the
    order of the ids; a table of malformed inputs through the real commands, none of which may end in an
    exception, an exit other than 1 or the catch-all code; and the proof that discarding a world removes a link
    in it and leaves the link's target;
  * the cases of mission CURR-TECHNICAL-REVIEW-V02-001 for the corrective review's points: the last line ending
    and blank lines named, and a character that cannot be seen shown by its code point (R2, TRV026 and TRV027);
    a comparison of several thousand texts checked against a continued-fraction reference (R1, TRV083); the
    message that lists the texts coded two ways (R4, TRV084); and a path of 40,000 characters at every place a
    command takes a path (R3, TRV087); and its cases of the reviewer's mission file written from one template
    (TRV100), the reference records (TRV101), the writer's number check (TRV102), the list of pointers into a
    file that lost text (TRV103), every existing brief staying valid (TRV104), and, from its addendum 1, the case
    worlds' copy of the template made as the build reads it, so that no case depends on the line endings a
    checkout gives (TRV105); and its cases of the findings ledger on two made-up reviews (TRV110), the closing
    rule (TRV111), the derivation computed again another way (TRV112), the decision list (TRV113), the carry into
    a next brief (TRV114), a finding's place (TRV115) and the ledger's commands (TRV116);
  * the cases of mission CURR-TECHNICAL-REVIEW-V03-001: a recheck taken only for a finding the review's kit carried
    exactly as the ledger holds it (R1, TRV117); the carry by name (TRV118); the carry across sets (R5, TRV119);
    the set the ledger knows for each finding, and a carry that feeds a brief across sets (TRV120); a ledger of
    0.2.0 read as 0.2.0 read it (TRV121); a find of the writer's own, entered and marked (R6, TRV122), and a
    finding like any other, decided, carried and rechecked (TRV123); the lines that link to a file the change
    removed, among the pointers (R3, TRV124); the decision list for a ledger that holds a changed finding (R4, the
    review's M10, TRV125); and, last, the standing case against the line-ending class (E3, TRV126): every file the
    two case harnesses copy from the repository into a case world, found from the self-test's list of inputs and
    from every copy they made during this run (watch_copies), has its line endings fixed by .gitattributes or is
    copied through the build's own reading;
  * the zero-write proof: the repository's tree (every file outside .git, _state, __pycache__ and _site) is
    hashed before and after every case, and a case that moves a byte fails.

Every case builds its world in its own new folder inside one world the run allocates through the repository's
scratch allocator (scripts/_scratch.py), off this repository; the run discards that world at the end, and
--keep-worlds keeps it for inspection. No network, no subprocess, no model. Evidence, not certification.
Exit 0 = every case passed.
"""
import argparse
import hashlib
import io
import json
import math
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import _scratch as scratch  # noqa: E402
import _technical_review as trv  # noqa: E402
import check_technical_review_records as trc  # noqa: E402
import technical_review_cli as cli  # noqa: E402

ROOT = trv.ROOT
FIX = trc.FIXTURES
SKIP_DIRS = (".git", "_state", "__pycache__", "_site")
RESULTS = []


def tree_digest(root):
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            with open(full, "rb") as fh:
                out[os.path.relpath(full, root).replace("\\", "/")] = hashlib.sha256(fh.read()).hexdigest()
    return out


class Run:
    def __init__(self):
        self.root = trc.run_root(prefix="v3-trv-")     # through scripts/_scratch.py
        self.n = 0
        self.tree_files = 0
        self.moved = 0

    def world(self, name):
        path = os.path.join(self.root, name)
        os.makedirs(path)
        return path

    def case(self, cid, title, fn):
        before = tree_digest(ROOT)
        try:
            problems = fn() or []
        except Exception as exc:  # noqa: BLE001  (a case that raises is a failed case, with its reason)
            problems = ["raised %s: %s" % (exc.__class__.__name__, exc)]
        after = tree_digest(ROOT)
        if before != after:
            moved = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            problems.append("the repository's tree moved: %s" % moved[:5])
            self.moved += 1
        self.tree_files = len(after)
        self.n += 1
        RESULTS.append((cid, not problems))
        print("  %-4s %s %s%s" % ("ok" if not problems else "FAIL", cid, trv.ascii_text(title),
                                  "" if not problems else ": " + trv.ascii_text("; ".join(map(str, problems))[:600])))


def expect(problems, condition, message):
    if not condition:
        problems.append(message)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def fixture_build(run, name, seed=trc.FIXTURE_SEED, brief="brief.yml", form="bundle", check_only=False):
    w = run.world(name)
    sets, lists = os.path.join(FIX, "sets"), os.path.join(FIX, "lists")
    if form == "bundle":
        e = trv.SetSpec("bundle_record", os.path.join(sets, "bundle.earlier.yml"))
        l_ = trv.SetSpec("bundle_record", os.path.join(sets, "bundle.later.yml"))
    else:
        e = trv.SetSpec("digest_list", os.path.join(lists, "earlier.sha256"), os.path.join(sets, "earlier"))
        l_ = trv.SetSpec("digest_list", os.path.join(lists, "later.sha256"), os.path.join(sets, "later"))
    out, wh = os.path.join(w, "out"), os.path.join(w, "wh")
    b = trv.build(os.path.join(FIX, brief), e, l_, out, wh, seed=seed, check_only=check_only)
    return b, out, wh


def kit_files(out):
    files = {}
    kit = os.path.join(out, "kit")
    for dirpath, _dirs, names in os.walk(kit):
        for name in names:
            full = os.path.join(dirpath, name)
            files[os.path.relpath(full, kit).replace("\\", "/")] = read(full)
    return files


class MemSet(trv.FileSet):
    def __init__(self, files):
        super().__init__("digest_list", None, "0" * 64, None)
        self.files = dict(files)


def edits_of(old, new, path="page.qmd"):
    """The edits of one text file, with the build's own proofs run on them."""
    a, b = MemSet({path: old.encode("utf-8")}), MemSet({path: new.encode("utf-8")})
    edits = trv.compute_edits(a, b)
    return edits, trv.prove_edits(a.files, b.files, edits)


# =====================================================================================================
# the committed records and cases
# =====================================================================================================
def committed(run):
    def positives():
        problems = []
        for label, probs in trc.positive_records(run.world("positive")):
            expect(problems, not probs, "%s: %s" % (label, probs[:2]))
        return problems
    run.case("TRV001", "the committed positive records are clean: both briefs, both forms of the build, and the "
             "good return", positives)
    covered, ok_all = set(), True
    case_root = run.world("cases")
    for case in trc.load_cases():
        holder = {}

        def one(case=case, holder=holder):
            neg, twin = trc.run_case(case, case_root)
            ok, detail = trc.case_verdict(case, neg, twin)
            holder["ok"] = ok
            return [] if ok else [detail]
        run.case(case["id"], "%s: %s" % (case.get("code"), case["title"]), one)
        if holder.get("ok"):
            covered.update(case["expect"])
        ok_all = ok_all and holder.get("ok", False)

    def coverage():
        missing = sorted(set(trv.CODES) - covered)
        return ["rule codes with no passing negative case: %s" % missing] if missing else []
    run.case("TRV002", "every rule code (%d) has a committed negative case that fails by it, with a clean twin"
             % len(trv.CODES), coverage)


# =====================================================================================================
# the sets and the edit list
# =====================================================================================================
LF_OLD = ("# Title\n\nIntro paragraph that stays the same.\n\nA paragraph that will be reworded a little.\n\n"
          "A paragraph that will be removed entirely from the page.\n\nClosing paragraph that stays.\n")
LF_NEW = ("# Title\n\nIntro paragraph that stays the same.\n\nA paragraph that has been reworded a little.\n\n"
          "Closing paragraph that stays.\n\nA new paragraph added at the end of the page.\n")


def edits_cases(run):
    def lf():
        problems = []
        edits, probs = edits_of(LF_OLD, LF_NEW)
        expect(problems, not probs, "proofs: %s" % probs)
        expect(problems, [e["kind"] for e in edits] == ["text replaced", "text removed", "text inserted"],
               "kinds %s" % [e["kind"] for e in edits])
        return problems
    run.case("TRV010", "the round trip on LF text: a reworded paragraph, a removed one and an added one, each its "
             "own edit, and the proofs hold", lf)

    def crlf():
        problems = []
        old, new = LF_OLD.replace("\n", "\r\n"), LF_NEW.replace("\n", "\r\n")
        edits, probs = edits_of(old, new)
        lf_edits, _p = edits_of(LF_OLD, LF_NEW)
        expect(problems, not probs, "proofs: %s" % probs)
        expect(problems, len(edits) == len(lf_edits), "CRLF gives %d edits, LF %d" % (len(edits), len(lf_edits)))
        expect(problems, all("\r\n" in (e["removed"] or "") + (e["added"] or "") for e in edits),
               "an edit's text lost its CRLF")
        expect(problems, [(e["earlier_line"], e["later_line"]) for e in edits] ==
               [(e["earlier_line"], e["later_line"]) for e in lf_edits], "lines differ between CRLF and LF")
        return problems
    run.case("TRV011", "the round trip on CRLF text keeps every CRLF and gives the same edits and lines as LF", crlf)

    def final_newline():
        problems = []
        for old, new in (("a\nb\nlast line", "a\nb\nlast line\n"), ("a\nb\nlast line\n", "a\nb\nlast line"),
                         ("a\nb\nlast line", "a\nb\nlast line changed"), ("x", "y"), ("", "only line\n"),
                         ("only line\n", "")):
            edits, probs = edits_of(old, new)
            expect(problems, not probs, "%r -> %r: %s" % (old, new, probs))
            expect(problems, bool(edits), "%r -> %r gave no edit" % (old, new))
        return problems
    run.case("TRV012", "the round trip with a missing final newline, either side, and empty files", final_newline)

    def insertion():
        problems = []
        edits, probs = edits_of("A first paragraph.\n\nA last paragraph.\n",
                                "A first paragraph.\n\nAn inserted paragraph of new text.\n\nA last paragraph.\n")
        expect(problems, not probs and len(edits) == 1 and edits[0]["kind"] == "text inserted"
               and edits[0]["earlier_lines"] == 0 and edits[0]["removed"] == "",
               "edits %s, proofs %s" % ([(e["kind"], e["earlier_lines"]) for e in edits], probs))
        return problems
    run.case("TRV013", "an insertion is one edit of kind `text inserted` with no earlier lines", insertion)

    def deletion():
        problems = []
        edits, probs = edits_of("A first paragraph.\n\nA paragraph that goes away.\n\nA last paragraph.\n",
                                "A first paragraph.\n\nA last paragraph.\n")
        expect(problems, not probs and len(edits) == 1 and edits[0]["kind"] == "text removed"
               and edits[0]["later_lines"] == 0 and edits[0]["added"] == "",
               "edits %s, proofs %s" % ([(e["kind"], e["later_lines"]) for e in edits], probs))
        return problems
    run.case("TRV014", "a deletion is one edit of kind `text removed` with no later lines", deletion)

    def neighbors():
        problems = []
        old = "Intro.\n\n- The first item says one thing here.\n\n- The second item says another thing.\n\nEnd.\n"
        new = "Intro.\n\n- The first item now says one thing here.\n\n- The second item says another thing too.\n\nEnd.\n"
        edits, probs = edits_of(old, new)
        expect(problems, not probs and len(edits) == 2, "%d edits, proofs %s" % (len(edits), probs))
        return problems
    run.case("TRV015", "two reworded neighboring list items give two edits", neighbors)

    def rewrite():
        problems = []
        old = ("Intro.\n\nThe moon orbits the earth once a month.\n\nTides follow the moon's pull on the sea.\n\n"
               "Sailors once read them from almanacs.\n\nEnd.\n")
        new = ("Intro.\n\nA wholly different first sentence about weather.\n\nRain falls when warm air rises.\n\n"
               "Forecasts come from computer models now.\n\nEnd.\n")
        edits, probs = edits_of(old, new)
        expect(problems, not probs and len(edits) == 1 and edits[0]["earlier_lines"] == 5
               and edits[0]["later_lines"] == 5, "edits %s, proofs %s" % (
                   [(e["earlier_lines"], e["later_lines"]) for e in edits], probs))
        return problems
    run.case("TRV016", "a rewritten passage of three paragraphs gives one edit", rewrite)

    def mixed():
        problems = []
        old = ("Intro.\n\nThe first paragraph explains the idea in plain words.\n\n"
               "The moon orbits the earth once a month.\n\nTides follow the moon's pull on the sea.\n\nEnd.\n")
        new = ("Intro.\n\nThe first paragraph explains the idea in plainer words.\n\n"
               "A wholly different sentence about weather.\n\nRain falls when warm air rises quickly.\n\nEnd.\n")
        edits, probs = edits_of(old, new)
        expect(problems, not probs and len(edits) == 2 and edits[0]["earlier_lines"] == 1
               and edits[1]["earlier_lines"] == 3, "edits %s, proofs %s" % (
                   [(e["earlier_line"], e["earlier_lines"]) for e in edits], probs))
        return problems
    run.case("TRV017", "a reworded first paragraph and a rewritten remainder give two edits", mixed)

    def blanks():
        problems = []
        para_old, para_new = "A paragraph that is reworded here.\n", "A paragraph that is reworded there.\n"
        both = edits_of("A.\n\n" + para_old + "\nZ.\n", "A.\n\n\n" + para_new + "\n\nZ.\n")
        expect(problems, not both[1] and len(both[0]) == 1,
               "blank lines differing on both sides: %d edits (want 1), proofs %s" % (len(both[0]), both[1]))
        one = edits_of("A.\n\n" + para_old + "\nZ.\n", "A.\n\n\n" + para_new + "\nZ.\n")
        expect(problems, not one[1] and len(one[0]) == 2 and one[0][1]["removed"] == para_old
               and one[0][1]["added"] == para_new,
               "blank lines differing before it only: %s (want the blank line and the paragraph apart), proofs %s"
               % ([(e["removed"], e["added"]) for e in one[0]], one[1]))
        return problems
    run.case("TRV018", "blank lines that differ beside a reworded paragraph: on both sides the run stays one edit; "
             "on one side the paragraph is its own edit and the blank line another (the rule as stated)", blanks)

    def files():
        problems = []
        w = run.world("files-kinds")
        earlier, later = os.path.join(w, "earlier"), os.path.join(w, "later")
        png_a = b"\x89PNG\r\n\x1a\n" + bytes(range(256))
        png_b = b"\x89PNG\r\n\x1a\n" + bytes(reversed(range(256)))
        content = {"earlier": {"notes/kept.md": b"# Kept\n\nSame text.\n", "notes/gone.md": b"# Gone\n\nRemoved.\n",
                               "img/chart.png": png_a},
                   "later": {"notes/kept.md": b"# Kept\n\nSame text.\n", "notes/new.md": b"# New\n\nAdded.\n",
                             "img/chart.png": png_b}}
        for side, files_ in content.items():
            lines = []
            for rel, data in sorted(files_.items()):
                full = os.path.join(w, side, *rel.split("/"))
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "xb") as fh:
                    fh.write(data)
                lines.append("%s *%s\n" % (hashlib.sha256(data).hexdigest(), rel))
            with open(os.path.join(w, side + ".sha256"), "xb") as fh:
                fh.write("".join(lines).encode("utf-8"))
        brief = os.path.join(w, "brief.yml")
        with open(os.path.join(FIX, "brief.edits-only.yml"), "rb") as fh:
            data = yaml.safe_load(fh.read().decode("utf-8"))
        data["protected_content"], data["parts"] = [], ["edits", "requests", "level_and_order"]
        del data["earlier_findings"]
        with open(brief, "xb") as fh:
            fh.write(yaml.safe_dump(data, sort_keys=False).encode("utf-8"))
        b = trv.build(brief, trv.SetSpec("digest_list", os.path.join(w, "earlier.sha256"), earlier),
                      trv.SetSpec("digest_list", os.path.join(w, "later.sha256"), later),
                      os.path.join(w, "out"), os.path.join(w, "wh"))
        expect(problems, b.stage == "ready", "the build stopped: %s" % b.problems)
        if b.stage != "ready":
            return problems
        kinds = {e["path"]: e for e in b.edits}
        expect(problems, sorted(kinds) == ["img/chart.png", "notes/gone.md", "notes/new.md"], "paths %s" % sorted(kinds))
        png = kinds["img/chart.png"]
        expect(problems, png["kind"] == "binary file replaced" and png["removed"] is None and png["added"] is None
               and png["earlier_sha256"] == hashlib.sha256(png_a).hexdigest()
               and png["later_sha256"] == hashlib.sha256(png_b).hexdigest(), "binary edit %s" % png)
        expect(problems, kinds["notes/gone.md"]["kind"] == "file removed"
               and kinds["notes/gone.md"]["removed"] == "# Gone\n\nRemoved.\n", "removed %s" % kinds["notes/gone.md"])
        expect(problems, kinds["notes/new.md"]["kind"] == "file added"
               and kinds["notes/new.md"]["added"] == "# New\n\nAdded.\n", "added %s" % kinds["notes/new.md"])
        got = kit_files(os.path.join(w, "out"))
        expect(problems, sorted(k for k in got if k.startswith("before/")) == ["before/img/chart.png",
                                                                               "before/notes/gone.md"],
               "before/ holds %s" % sorted(k for k in got if k.startswith("before/")))
        expect(problems, got.get("before/img/chart.png") == png_a and got.get("after/img/chart.png") == png_b,
               "the binary copies are not byte for byte")
        return problems
    run.case("TRV019", "a file added, a file removed and a binary file replaced: their kinds, texts and digests, and "
             "the kit's before/ and after/", files)

    def places():
        problems = []
        b, out, _wh = fixture_build(run, "places")
        files = kit_files(out)

        def lines_of(path):
            return files[path].decode("utf-8").split("\n")
        for e in b.edits:
            if e["kind"] in trv.TEXT_KINDS:
                a = files[e["earlier_file"]].decode("utf-8")
                z = files[e["later_file"]].decode("utf-8")
                got_a = "".join(trv.split_lines(a)[e["earlier_line"] - 1:e["earlier_line"] - 1 + e["earlier_lines"]])
                got_z = "".join(trv.split_lines(z)[e["later_line"] - 1:e["later_line"] - 1 + e["later_lines"]])
                expect(problems, got_a == e["removed"] and got_z == e["added"], "%s is not at its lines" % e["edit_id"])
        for i in json.loads(files["items.json"].decode("utf-8")):
            first = i["text"].split("\n")[0].strip()
            expect(problems, lines_of(i["file"])[i["line"] - 1].strip().startswith(first), "%s" % i["item_id"])
        for s in json.loads(files["sections.json"].decode("utf-8")):
            expect(problems, lines_of(s["file"])[s["line"] - 1].rstrip() == "#" * s["level"] + " " + s["heading"],
                   "%s" % s["section_id"])
        for f in json.loads(files["earlier-findings.json"].decode("utf-8")):
            rel = f["file"][len("after/"):]
            path = ("before/" if "before/" + rel in files else "after/") + rel
            expect(problems, f["quote"] in lines_of(path)[f["line"] - 1], "%s" % f["finding_id"])
        return problems
    run.case("TRV020", "every stated place, found again by reading the kit's own files: each edit's two texts, each "
             "item's first line, each section's heading, each carried finding's quote", places)

    def ids_stable():
        problems = []
        b1, out1, _ = fixture_build(run, "ids-1")
        b2, out2, _ = fixture_build(run, "ids-2")
        expect(problems, [e["edit_id"] for e in b1.edits] == ["e%03d" % (n + 1) for n in range(len(b1.edits))],
               "ids are not e001 on")
        expect(problems, [(e["path"], e["earlier_line"] or 0) for e in b1.edits] ==
               sorted((e["path"], e["earlier_line"] or 0) for e in b1.edits), "edits are not in order of path and position")
        expect(problems, read(os.path.join(out1, "kit", "edits.json")) == read(os.path.join(out2, "kit", "edits.json")),
               "the same sets gave a different edits.json")
        return problems
    run.case("TRV021", "edit ids run e001 on, in order of path and position, and the same sets give the same list",
             ids_stable)

    def no_writer_text():
        problems = []
        b, _out, _wh = fixture_build(run, "no-writer")
        fields = {"edit_id", "path", "kind", "unit", "earlier_file", "earlier_line", "earlier_lines", "earlier_heading",
                  "later_file", "later_line", "later_lines", "later_heading", "removed", "added", "words_removed",
                  "words_added", "earlier_sha256", "later_sha256", "invisible_difference", "invisible_characters"}
        expect(problems, all(set(e) == fields for e in b.edits), "an edit has other fields")
        return problems
    run.case("TRV022", "the edit list carries no text from the writer of the change: every edit has exactly the "
             "computed fields, and no label, note or reason", no_writer_text)

    def words():
        problems = []
        b, _out, _wh = fixture_build(run, "words")
        import _course_draft as draft  # noqa: PLC0415  (the kernel's own counter, read-only)
        for e in b.edits:
            if e["path"].endswith(".qmd"):
                expect(problems, e["words_removed"] == draft.prose_word_count(e["removed"] or "")
                       and e["words_added"] == draft.prose_word_count(e["added"] or ""), "%s words" % e["edit_id"])
            else:
                expect(problems, e["words_removed"] is None and e["words_added"] is None, "%s has words" % e["edit_id"])
        return problems
    run.case("TRV023", "prose words are the Course Draft kernel's own count, for .qmd pages only", words)

    def forms_agree():
        problems = []
        b1, out1, _ = fixture_build(run, "forms-bundle", seed=None, brief="brief.edits-only.yml")
        b2, out2, _ = fixture_build(run, "forms-list", seed=None, brief="brief.edits-only.yml", form="list")
        pages1 = [(e["path"], e["removed"], e["added"]) for e in b1.edits if e["path"].endswith(".qmd")]
        pages2 = [(e["path"], e["removed"], e["added"]) for e in b2.edits if e["path"].endswith(".qmd")]
        expect(problems, b1.stage == b2.stage == "ready" and pages1 == pages2, "the page edits differ between forms")
        expect(problems, sorted(e["path"] for e in b1.edits if not e["path"].endswith(".qmd")) ==
               ["assets/figures/unit-01/flow-diagram.svg", "assets/figures/unit-01/table-sketch.svg"]
               and sorted(e["path"] for e in b2.edits if not e["path"].endswith(".qmd")) ==
               ["assets/unit-01/flow-diagram.svg", "assets/unit-01/table-sketch.svg"],
               "figures are not at the bundle's dest and the list's path")
        return problems
    run.case("TRV024", "the same pair as bundle records and as digest lists gives the same page edits; a bundle "
             "places each file at its dest and a list keeps its relative path", forms_agree)

    def invisible():
        problems = []
        base = "# Title\n\nA line that stays.\nA line with some words.\nThe last line.\n"
        shapes = {"line endings": (base, base.replace("stays.\n", "stays.\r\n").replace("words.\n", "words.\r\n")),
                  "trailing spaces or tabs": (base, base.replace("words.\n", "words. \t\n")),
                  "a byte-order mark": (base, trv.BOM + base)}
        for want, (old, new) in shapes.items():
            edits, probs = edits_of(old, new)
            expect(problems, not probs and len(edits) == 1 and edits[0]["invisible_difference"] == [want],
                   "%s: edits %s, proofs %s" % (want, [e["invisible_difference"] for e in edits], probs))
            md = trv.render_edits(edits)
            line = trv.invisible_sentence([want])
            expect(problems, line in md and md.index(line) < md.index("Removed:") and trv.INVISIBLE_WORDS[want] in line,
                   "%s: EDITS.md does not name it in one line before the texts" % want)
            expect(problems, "1 edit in 1 file." in md, "%s: the header does not read one edit in one file" % want)
        both = base.replace("words.\n", "words. \r\n")
        edits, _p = edits_of(base, both)
        expect(problems, edits and edits[0]["invisible_difference"] == ["line endings", "trailing spaces or tabs"],
               "two kinds at once: %s" % [e["invisible_difference"] for e in edits])
        worded, probs = edits_of(base, base.replace("some words", "other words"))
        md = trv.render_edits(worded)
        expect(problems, not probs and worded[0]["invisible_difference"] is None and "Nothing visible differs" not in md,
               "an edit that differs in words carries the line or the field")
        mid = edits_of(base, base.replace("A line that stays.", trv.BOM + "A line that stays."))[0]
        expect(problems, mid and mid[0]["invisible_difference"] is None,
               "a U+FEFF inside a file is not a byte-order mark: %s" % [e["invisible_difference"] for e in mid])
        a = MemSet({"one.md": b"a\n", "two.md": b"b\n"})
        z = MemSet({"one.md": b"a2\n", "two.md": b"b2\n"})
        expect(problems, "2 edits in 2 files." in trv.render_edits(trv.compute_edits(a, z)), "the plural header")
        return problems
    run.case("TRV025", "a text edit that differs only in line endings, trailing spaces or tabs, or a leading byte-"
             "order mark says which, in one line of EDITS.md before its texts and in edits.json's one field; an edit "
             "that differs in words carries neither; the header reads one edit in one file", invisible)

    def last_ending_and_blank_lines():
        # review point R2 (mission CURR-TECHNICAL-REVIEW-V02-001): the two kinds the corrective did not name
        problems = []
        shapes = (
            ("the last line ending", "# Title\n\nA first line.\nThe last line.\n", "# Title\n\nA first line.\nThe last line."),
            ("the last line ending", "# Title\n\nThe last line.", "# Title\n\nThe last line.\n"),
            ("blank lines", "# Title\n\nA paragraph here.\n\nAnother paragraph.\n",
             "# Title\n\nA paragraph here.\n\n\nAnother paragraph.\n"),
            ("blank lines", "# Title\n\nA paragraph here.\n\n\n\nAnother paragraph.\n",
             "# Title\n\nA paragraph here.\n\nAnother paragraph.\n"))
        for want, old, new in shapes:
            edits, probs = edits_of(old, new)
            got = [e["invisible_difference"] for e in edits]
            expect(problems, not probs and edits and all(g == [want] for g in got),
                   "%s: edits %s, proofs %s" % (want, [(e["kind"], e["invisible_difference"]) for e in edits], probs))
            md = trv.render_edits(edits)
            line = trv.invisible_sentence([want])
            expect(problems, line in md and trv.INVISIBLE_WORDS[want] in line
                   and md.index(line) < min(i for i in (md.find("Removed:"), md.find("Added:")) if i >= 0),
                   "%s: EDITS.md does not name it in one line before the texts" % want)
            data = json.loads(trv.dump_json(edits).decode("utf-8"))
            expect(problems, [e["invisible_difference"] for e in data] == got, "%s: edits.json differs" % want)
        both, probs = edits_of("# T\n\nOne line.\n\nLast line.\n", "# T\n\nOne line.\n\nLast line.")
        expect(problems, not probs and both and both[-1]["invisible_difference"] == ["the last line ending"],
               "a final line ending dropped: %s" % [e["invisible_difference"] for e in both])
        worded, probs = edits_of("# T\n\nThe last line.\n", "# T\n\nThe last word")
        expect(problems, not probs and worded[0]["invisible_difference"] is None, "an edit that also differs in "
               "words is named as an unseen difference: %s" % worded[0]["invisible_difference"])
        return problems
    run.case("TRV026", "a text edit that differs only in the line ending at its end, or only in blank lines (an "
             "inserted or removed blank line included), says so in one line of EDITS.md before its texts and in "
             "edits.json's same field; an edit that also differs in words says neither (review point R2)",
             last_ending_and_blank_lines)

    def code_points():
        problems = []
        base = "# Title\n\nThe mean is 4 kg here.\nA cafe sells tea.\n"
        shapes = (("U+00A0", base, base.replace("4 kg", "4 kg")),
                  ("U+200B", base, base.replace("mean is", "mean​ is")),
                  ("U+0301", base.replace("cafe", "café"), base.replace("cafe", "café")),
                  ("U+2009", base, base.replace("4 kg", "4 kg")))
        for want, old, new in shapes:
            edits, probs = edits_of(old, new)
            chars = [c for e in edits for c in (e["invisible_characters"] or [])]
            expect(problems, not probs and [c["code_point"] for c in chars] == [want]
                   and chars[0]["text"] == "added" and chars[0]["line"] == 1,
                   "%s: invisible characters %s, proofs %s" % (want, chars, probs))
            md = trv.render_edits(edits)
            line = trv.invisible_characters_line(chars, "added")
            expect(problems, line is not None and line in md and want in line
                   and md.index("Added:") < md.index(line), "%s: EDITS.md does not show it beside the added text" % want)
            data = json.loads(trv.dump_json(edits).decode("utf-8"))
            expect(problems, [c for e in data for c in (e["invisible_characters"] or [])] == chars,
                   "%s: edits.json does not say the same" % want)
        worded, probs = edits_of(base, base.replace("tea", "coffee"))
        expect(problems, not probs and all(e["invisible_characters"] is None for e in worded)
               and "Characters that cannot be seen" not in trv.render_edits(worded),
               "an edit with no such character names one")
        removed, _p = edits_of(base.replace("tea", "tea­"), base.replace("tea", "milk"))
        rc = [c for e in removed for c in (e["invisible_characters"] or [])]
        expect(problems, [(c["text"], c["code_point"]) for c in rc] == [("removed", "U+00AD")]
               and "in the removed text" in trv.render_edits(removed), "a soft hyphen in the removed text: %s" % rc)
        return problems
    run.case("TRV027", "a character a reader cannot see (a no-break or thin space, a zero-width space, a soft hyphen, "
             "a combining mark) is shown in EDITS.md by its code point beside the text that holds it, and edits.json "
             "carries the same in the field invisible_characters; an edit with none carries null (review point R2)",
             code_points)


# =====================================================================================================
# the brief, the items and the coding list
# =====================================================================================================
def brief_items_cases(run):
    def rendered():
        problems = []
        b, out, _wh = fixture_build(run, "render")
        text = read(os.path.join(out, "kit", "REQUESTS.md")).decode("utf-8")
        for section, key in (("requests", "request_id"), ("standing_rules", "rule_id"),
                             ("protected_content", "protection_id")):
            for e in b.brief[section]:
                head = '**%s.** "%s" (%s, %s' % (e[key], e["words"], e["said_by"], e["said_on"])
                expect(problems, head in text, "%s is not rendered verbatim with who and when" % e[key])
        expect(problems, "A reading by the orchestrating session, kept apart from the words: The orchestrating "
               "session read this as covering the page and its figure." in text, "the reading is not introduced")
        ideas = text.index("The protected ideas:")
        expect(problems, ideas < text.index("- the median resists one extreme value") <
               text.index("Expressly not protected:") < text.index("- computing the mean of a short list"),
               "the protected ideas and what is not protected are not listed together")
        return problems
    run.case("TRV030", "REQUESTS.md holds every words value verbatim, in quotation marks, with who and when; a "
             "reading is introduced as the orchestrating session's; the protected ideas stand beside what is not "
             "protected", rendered)

    def carried():
        problems = []
        _b, out, _wh = fixture_build(run, "carried")
        got = json.loads(read(os.path.join(out, "kit", "earlier-findings.json")).decode("utf-8"))
        src = json.loads(read(os.path.join(FIX, "earlier-return", "findings.json")).decode("utf-8"))
        want = [f for f in src if f["finding_id"] in ("F-001", "F-002")]
        expect(problems, got == want and [list(f) for f in got] == [list(f) for f in want],
               "the carried findings are not exactly as returned")
        return problems
    run.case("TRV031", "earlier-findings.json holds the carried findings, each object exactly as returned, and no "
             "other", carried)

    def dates():
        problems = []
        b, _out, _wh = fixture_build(run, "dates", check_only=True)
        expect(problems, b.brief["requests"][0]["said_on"] == "2026-01-05", "said_on %r" % b.brief["requests"][0]["said_on"])
        return problems
    run.case("TRV032", "a date written without quotation marks in the brief is read as its text", dates)

    def statuses():
        problems = []
        b, _out, _wh = fixture_build(run, "statuses", check_only=True)
        st = {i["item_id"]: i["status"] for i in b.items}
        want = {"E-unit-01-p1": "changed", "L-unit-01-p1": "changed", "E-unit-01-p2": "same", "E-unit-01-p3": "dropped",
                "L-unit-01-p3": "new", "L-unit-01-p4": "same", "L-unit-01-w1": "same", "L-unit-01-t1": "same",
                "L-unit-02-p1": "same"}
        expect(problems, all(st.get(k) == v for k, v in want.items()), "statuses %s" % {k: st.get(k) for k in want})
        expect(problems, {i["status"] for i in b.items} == set(trv.STATUSES), "not all four statuses occur")
        sec = {(s["section_id"], s["status"]) for s in b.sections}
        expect(problems, ("L-unit-01-s06", "changed") in sec and ("L-unit-02-s06", "same") in sec, "section statuses")
        return problems
    run.case("TRV040", "each of the four statuses: same, changed, new and dropped, as the fixture's changes imply",
             statuses)

    def code_rule():
        problems = []
        b, _out, _wh = fixture_build(run, "code-rule", check_only=True)
        for i in b.items:
            want = i["status"] != "same" or (i["version"] == "later" and i["kind"] == "practice question")
            expect(problems, i["code"] == want, "%s coded %s" % (i["item_id"], i["code"]))
        return problems
    run.case("TRV041", "the coding rule: an item is coded when its status is not same, and every later practice "
             "question is coded", code_rule)

    def d1():
        problems = []
        b, out, _wh = fixture_build(run, "d1")
        for i in b.items:
            page = read(os.path.join(out, "kit", *i["file"].split("/"))).decode("utf-8").split("\n")
            first = i["text"].split("\n")[0].strip()
            hits = [n + 1 for n, ln in enumerate(page) if ln.strip() == first or ln.strip().startswith(first)]
            expect(problems, i["line"] in hits, "%s line %d, text found on %s" % (i["item_id"], i["line"], hits))
            if i["kind"] != "practice question":
                expect(problems, i["line"] == i["heading_line"] + 2 and page[i["heading_line"]] == "",
                       "%s: a blank line follows its heading, so its text starts two lines below" % i["item_id"])
        return problems
    run.case("TRV042", "the D1 regression: with a blank line after each heading, every item's line is the line "
             "where its text starts (the hand-built kit's were one or two early)", d1)

    def hidden():
        problems = []
        b, out, wh = fixture_build(run, "hidden")
        files = kit_files(out)
        clist = json.loads(files["coding_items.json"].decode("utf-8"))
        ids = [e["coding_id"] for e in clist["entries"]]
        expect(problems, all(set(e) == {"coding_id", "kind", "unit", "text"} for e in clist["entries"]),
               "an entry has other fields")
        expect(problems, ids == sorted(ids), "the entries are not ordered by coding id")
        item_ids = [i["item_id"] for i in b.items]
        blob = json.dumps(clist)
        expect(problems, not any(x in blob for x in item_ids + ["before/", "after/", ".qmd", '"earlier"', '"later"']),
               "the coding list names an item id, a file or a version")
        expect(problems, all(re.match(r"^c[0-9a-f]{10,}$", c) for c in ids), "a coding id is not opaque")
        seed = trc.FIXTURE_SEED
        expect(problems, not any(seed.encode("utf-8") in v for v in files.values()), "the seed stands in a kit file")
        expect(problems, read(os.path.join(wh, "seed.txt")).decode("utf-8").strip() == seed, "the seed is not withheld")
        return problems
    run.case("TRV050", "the coding list holds no trace of the version: four fields, ordered by opaque id, no item "
             "id, file or version, and the seed in no kit file", hidden)

    def seeds():
        problems = []
        b1, _o1, _w1 = fixture_build(run, "seed-1", check_only=True)
        b2, _o2, _w2 = fixture_build(run, "seed-1b", check_only=True)
        b3, _o3, _w3 = fixture_build(run, "seed-2", seed=trc.OTHER_SEED, check_only=True)
        i1 = {k["item_id"]: k["coding_id"] for k in b1.key}
        i2 = {k["item_id"]: k["coding_id"] for k in b2.key}
        i3 = {k["item_id"]: k["coding_id"] for k in b3.key}
        expect(problems, i1 == i2, "the same seed gave different ids")
        expect(problems, set(i1) == set(i3) and all(i1[k] != i3[k] for k in i1), "a different seed kept an id")
        expect(problems, b1.kit["coding_items.json"] != b3.kit["coding_items.json"], "a different seed, the same list")
        return problems
    run.case("TRV051", "the same seed gives the same coding ids; a different seed gives different ones", seeds)

    def key():
        problems = []
        b, _out, wh = fixture_build(run, "key")
        k = json.loads(read(os.path.join(wh, "coding_key.json")).decode("utf-8"))
        items = {i["item_id"]: i for i in b.items}
        coded = {i["item_id"] for i in b.items if i["code"]}
        expect(problems, sorted(r["coding_id"] for r in k) == sorted(e["coding_id"] for e in b.coding["entries"]),
               "the key does not cover exactly the coding ids")
        expect(problems, {r["item_id"] for r in k} == coded and len(k) == len(coded), "the key does not map every item")
        for r in k:
            i = items[r["item_id"]]
            expect(problems, (r["version"], r["unit"], r["status"], r["counterpart"], r["kind"]) ==
                   (i["version"], i["unit"], i["status"], i["counterpart"], i["kind"]), "%s" % r["coding_id"])
        return problems
    run.case("TRV052", "the key is complete: one row per coding id, giving the item, version, unit, status and "
             "counterpart, written only to the withheld folder", key)


# =====================================================================================================
# the kit, the return, the comparison and the command line
# =====================================================================================================
TIME_RX = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}")
DRIVE_RX = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]")

# Two made-up codings for the comparison's accounting (TRV081, TRV082): in the first, one text stands twice with
# two levels and another twice with one level (once with its whitespace changed); each coding has a text of its own.
SCALE = ["remember", "understand", "apply", "analyze", "evaluate", "create"]
T_ONE = "Explain your answer in one sentence."
T_TWO = "Compute the mean of 2, 4 and 9."
ACCOUNT_FIRST = [("c01", "unit-01", T_ONE, "apply"), ("c02", "unit-02", T_ONE, "analyze"),
                 ("c03", "unit-01", T_TWO, "apply"), ("c04", "unit-01", "Compute the  mean of 2, 4\nand 9.", "apply"),
                 ("c05", "unit-01", "Name the median of the list.", "remember")]
ACCOUNT_SECOND = [("c91", "unit-01", T_ONE, "analyze"), ("c92", "unit-01", T_TWO, "apply"),
                  ("c93", "unit-03", "Say which summary resists one extreme value.", "create")]


def write_coding(w, name, rows):
    """(levels path, coding list path) for one made-up coding: rows of (coding id, unit, text, level)."""
    clist = {"schema_type": trv.CODING_SCHEMA, "scale": SCALE,
             "entries": [{"coding_id": c, "kind": "practice question", "unit": u, "text": t} for c, u, t, _l in rows]}
    levels = [{"coding_id": c, "level": lv, "reason": "a level written for the case"} for c, _u, _t, lv in rows]
    paths = (os.path.join(w, name + ".levels.json"), os.path.join(w, name + ".list.json"))
    for path, value in zip(paths, (levels, clist)):
        with open(path, "xb") as fh:
            fh.write(json.dumps(value, indent=1).encode("utf-8"))
    return paths


def reverse_ids(rows):
    """The same coding with its ids given in reverse order and its entries listed in reverse."""
    ids = sorted(c for c, _u, _t, _l in rows)
    flip = dict(zip(ids, reversed(ids)))
    return [(flip[c], u, t, lv) for c, u, t, lv in reversed(rows)]


def independent_accounting(first, second):
    """The comparison's counts, counted here with sets and without the module."""
    def groups(rows):
        g = {}
        for _c, _u, t, lv in rows:
            g.setdefault(" ".join(t.split()), set()).add(lv)
        return g
    ga, gb = groups(first), groups(second)
    shared = set(ga) & set(gb)
    compared = {t for t in shared if len(ga[t]) == 1 and len(gb[t]) == 1}
    return {"texts_in_both": len(shared), "texts_compared": len(compared), "texts_in_both_left_out": len(shared - compared),
            "agree": sum(1 for t in compared if ga[t] == gb[t]), "texts_only_in_first": len(set(ga) - set(gb)),
            "texts_only_in_second": len(set(gb) - set(ga)),
            "first_coding": {"entries": len(first), "distinct_texts": len(ga), "repeated_entries": len(first) - len(ga),
                             "texts_coded_two_ways": sum(1 for v in ga.values() if len(v) > 1)},
            "second_coding": {"entries": len(second), "distinct_texts": len(gb),
                              "repeated_entries": len(second) - len(gb),
                              "texts_coded_two_ways": sum(1 for v in gb.values() if len(v) > 1)}}


def _continued_fraction(x, a, b):
    """The continued fraction of the incomplete beta function (modified Lentz's method), for the reference."""
    tiny, qab, qap, qam = 1e-300, a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 1000000):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + aa / c
            c = c if abs(c) > tiny else tiny
            step = d * c
            h *= step
        if abs(step - 1.0) < 1e-16:
            break
    return h


def reference_beta_cdf(x, a, b):
    """I_x(a, b) by the continued fraction: another way than the module's sum of binomial terms (review point R1)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _continued_fraction(x, a, b) / a
    return 1.0 - front * _continued_fraction(1.0 - x, b, a) / b


def reference_beta_quantile(q, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if reference_beta_cdf(mid, a, b) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def accounting_identity(report):
    """The identity the report's numbers satisfy (RETURN_A states it): for each coding, entries = distinct texts
    + repeated entries; distinct texts = texts in both + texts only in that coding; texts in both = texts compared
    + texts in both left out; texts compared = agree + coded differently; and the texts coded two ways are listed."""
    out = []
    one, two = report["first_coding"], report["second_coding"]
    for label, c in (("first", one), ("second", two)):
        if c["entries"] != c["distinct_texts"] + c["repeated_entries"]:
            out.append("%s: entries != distinct texts + repeated entries" % label)
        if c["texts_coded_two_ways"] != sum(1 for x in report["texts_coded_two_ways"] if x["coding"] == label):
            out.append("%s: the texts coded two ways are not each listed" % label)
    if one["distinct_texts"] != report["texts_in_both"] + report["texts_only_in_first"]:
        out.append("first: distinct texts != texts in both + only in the first")
    if two["distinct_texts"] != report["texts_in_both"] + report["texts_only_in_second"]:
        out.append("second: distinct texts != texts in both + only in the second")
    if report["texts_in_both"] != report["texts_compared"] + report["texts_in_both_left_out"]:
        out.append("texts in both != texts compared + texts left out")
    if report["texts_compared"] != report["agree"] + len(report["coded_differently"]):
        out.append("texts compared != agree + coded differently")
    if sum(u["texts"] for u in report["by_unit"].values()) != report["texts_compared"]:
        out.append("the units do not add up to the texts compared")
    return out


def kit_cases(run):
    def layout():
        problems = []
        b, out, wh = fixture_build(run, "layout")
        files = kit_files(out)
        later = {k[len("after/"):]: v for k, v in files.items() if k.startswith("after/")}
        before = {k[len("before/"):]: v for k, v in files.items() if k.startswith("before/")}
        expect(problems, later == b.later.files, "after/ is not the whole later set byte for byte")
        want_before = {p: d for p, d in b.earlier.files.items() if b.later.files.get(p) != d}
        expect(problems, before == want_before, "before/ is not exactly the earlier files that differ")
        expect(problems, {k for k in files if "/" not in k} == {
            "REQUESTS.md", "edits.json", "EDITS.md", "forms.json", "FORMS.md", "items.json", "sections.json",
            "ITEMS.md", "coding_items.json", "earlier-findings.json", "KIT.yml", "PINS.sha256",
            # mission CURR-TECHNICAL-REVIEW-V02-001: the mission file (RS2) and the list of pointers (RS9)
            "MISSION.md", "pointers.json"},
            "the kit's top-level files are %s" % sorted(k for k in files if "/" not in k))
        expect(problems, os.path.isdir(os.path.join(out, "return")) and not os.listdir(os.path.join(out, "return")),
               "return/ is not an empty folder")
        report = json.loads(read(os.path.join(wh, "BUILD_REPORT.json")).decode("utf-8"))
        expect(problems, report["pins_sha256"] == hashlib.sha256(files["PINS.sha256"]).hexdigest(),
               "the build report's pins digest")
        expect(problems, sorted(os.listdir(wh)) == ["BUILD_REPORT.json", "coding_key.json", "seed.txt"],
               "the withheld folder holds %s" % sorted(os.listdir(wh)))
        pins = files["PINS.sha256"].decode("utf-8").splitlines()
        expect(problems, sorted(p.split(" *", 1)[1] for p in pins) == sorted(k for k in files if k != "PINS.sha256"),
               "the pins do not name every kit file but themselves")
        return problems
    run.case("TRV060", "the kit's layout: after/ the whole later set, before/ only what differs, the lists and "
             "forms, an empty return/, and the withheld key, seed and build report", layout)

    def same_twice():
        problems = []
        _b1, out1, _w1 = fixture_build(run, "twice-1")
        _b2, out2, _w2 = fixture_build(run, "twice-2")
        expect(problems, kit_files(out1) == kit_files(out2), "two builds of the same inputs differ")
        return problems
    run.case("TRV061", "the same inputs and seed, built twice into two folders, give byte-identical kits and pins",
             same_twice)

    def no_time_or_path():
        problems = []
        _b, out, _wh = fixture_build(run, "no-path")
        for rel, data in kit_files(out).items():
            if rel.startswith(("after/", "before/")):
                continue
            text = data.decode("utf-8")
            for needle in (out, run.root, ROOT, FIX, os.path.expanduser("~")):
                for form in (needle, needle.replace("\\", "/")):
                    expect(problems, form.lower() not in text.lower(), "%s holds a machine path" % rel)
            expect(problems, not DRIVE_RX.search(text) and "\\\\?\\" not in text, "%s holds a drive path" % rel)
            expect(problems, not TIME_RX.search(text), "%s holds a time" % rel)
        return problems
    run.case("TRV062", "no time and no machine path in any kit file the build writes", no_time_or_path)

    def check_only():
        problems = []
        w = run.world("check-only")
        before = tree_digest(w)
        b, out, wh = fixture_build(run, "check-only-build", check_only=True)
        real, _o, _w = fixture_build(run, "check-only-real")
        expect(problems, not os.path.exists(out) and not os.path.exists(wh), "check-only wrote its folders")
        expect(problems, b.report["pins_sha256"] == real.report["pins_sha256"], "check-only reports another kit")
        expect(problems, tree_digest(w) == before, "check-only moved a byte")
        buf = io.StringIO()
        rc = cli.main(["build", "--brief", os.path.join(FIX, "brief.yml"),
                       "--earlier-bundle", os.path.join(FIX, "sets", "bundle.earlier.yml"),
                       "--later-bundle", os.path.join(FIX, "sets", "bundle.later.yml"),
                       "--out", os.path.join(w, "o"), "--withheld", os.path.join(w, "h"),
                       "--seed", trc.FIXTURE_SEED, "--check"], stream=buf)
        payload = json.loads(buf.getvalue())
        expect(problems, rc == 0 and payload["wrote"] is False and not os.listdir(w),
               "the command's check-only mode wrote or failed (exit %d)" % rc)
        return problems
    run.case("TRV063", "check-only mode prints the build report of the same kit and writes nothing", check_only)

    def refused_writes_nothing():
        problems = []
        w = run.world("refused")
        sets = os.path.join(w, "sets")
        shutil.copytree(os.path.join(FIX, "sets"), sets)
        page = os.path.join(sets, "later", "notes", "unit-02.qmd")
        with open(page, "ab") as fh:
            fh.write(b"\nOne more line.\n")
        b = trv.build(os.path.join(FIX, "brief.yml"),
                      trv.SetSpec("bundle_record", os.path.join(sets, "bundle.earlier.yml")),
                      trv.SetSpec("bundle_record", os.path.join(sets, "bundle.later.yml")),
                      os.path.join(w, "out"), os.path.join(w, "wh"), seed=trc.FIXTURE_SEED)
        expect(problems, b.stage == "sets" and trv.codes_of(b.problems) == ["SET_DIGEST_MISMATCH"],
               "stage %s, codes %s" % (b.stage, trv.codes_of(b.problems)))
        expect(problems, not os.path.exists(os.path.join(w, "out")) and not os.path.exists(os.path.join(w, "wh")),
               "a refused build wrote")
        return problems
    run.case("TRV064", "a refused build writes nothing: the refusal comes before either folder exists",
             refused_writes_nothing)

    def good_return():
        problems = []
        b, out, wh = fixture_build(run, "good-return")
        trc._copy_tree(os.path.join(FIX, "return"), os.path.join(out, "return"), set())
        found, summary = trv.check_return(out, wh)
        expect(problems, not found, "problems %s" % found)
        expect(problems, summary.get("edit_checks_by_result") == {"finding": 1, "no finding": len(b.edits) - 1},
               "edit checks by result %s" % summary.get("edit_checks_by_result"))
        expect(problems, summary.get("recomputed_entries") == 2 and len(summary["recomputed_that_do_not_agree"]) == 1,
               "recomputed %s" % summary.get("recomputed_that_do_not_agree"))
        expect(problems, [c[1] for c in summary.get("corrections", [])] == ["resolved", "partly resolved"],
               "corrections %s" % summary.get("corrections"))
        expect(problems, summary.get("observations") == 1 and len(summary.get("findings", [])) == 1, "counts")
        table = summary.get("coding_by_unit_version_level") or {}
        total = sum(n for u in table.values() for v in u.values() for n in v.values())
        expect(problems, total == len(b.coding["entries"]), "the coding table counts %d of %d" % (
            total, len(b.coding["entries"])))
        pairs = {p["later_item"]: p for p in summary.get("changed_or_replaced_items", [])}
        expect(problems, set(pairs) == {"L-unit-01-p1", "L-unit-01-p3"} and pairs["L-unit-01-p3"]["earlier_item"] ==
               "E-unit-01-p3" and all(p["level_before"] and p["level_after"] for p in pairs.values()),
               "changed or replaced items %s" % pairs)
        return problems
    run.case("TRV070", "the good return passes with no problem, and the summary is read from the files: edit "
             "checks by result, recomputed entries, corrections, findings, observations, and with the key the "
             "coding by unit, version and level and each changed or replaced item's two levels", good_return)

    def coverage():
        problems = []
        _b, out, wh = fixture_build(run, "covered")
        trc._copy_tree(os.path.join(FIX, "return"), os.path.join(out, "return"), set())
        unread = run.world("covered-unreadable-report")
        for name in os.listdir(wh):
            shutil.copyfile(os.path.join(wh, name), os.path.join(unread, name))
        with open(os.path.join(unread, "BUILD_REPORT.json"), "wb") as fh:
            fh.write(b"not json\n")
        for argv, rc_want, pins, coding in (
                (["check-pins", "--out", out, "--withheld", wh], 0, True, False),
                (["check-pins", "--out", out], 0, False, False),
                (["check-pins", "--out", out, "--withheld", unread], 1, False, False),
                (["check-return", "--out", out, "--withheld", wh], 0, True, True),
                (["check-return", "--out", out], 0, False, False),
                (["check-return", "--out", out, "--withheld", unread], 1, False, False)):
            buf = io.StringIO()
            rc = cli.main(argv, stream=buf)
            got = json.loads(buf.getvalue()).get("covered")
            want = {"pins_compared_with_build_report": pins, "coding_summary_made": coding}
            expect(problems, rc == rc_want and got == want, "%s %s: exit %d, covered %s (want %d, %s)" % (
                argv[0], "with the withheld folder" if "--withheld" in argv else "without it", rc, got, rc_want, want))
        return problems
    run.case("TRV071", "check-pins and check-return print what they covered: the pins file compared with the build "
             "report only when the withheld folder was given and the comparison ran, and the coding summary only "
             "when it was made; each value of each is seen", coverage)

    def compare():
        problems = []
        b, out, _wh = fixture_build(run, "compare")
        w = run.world("compare-second")
        first_levels = os.path.join(FIX, "return", "levels.json")
        first_list = os.path.join(out, "kit", "coding_items.json")
        same, report = trv.compare_codings(first_levels, first_list, first_levels, first_list, "analyze")
        expect(problems, not same and report["agree"] == report["texts_in_both"] == len(b.coding["entries"])
               and report["scale"]["kappa"] == 1.0, "identical codings %s" % report)
        rows = json.loads(read(first_levels).decode("utf-8"))
        scale = b.coding["scale"]
        rows[0]["level"] = scale[(scale.index(rows[0]["level"]) + 1) % len(scale)]
        rows[1]["level"] = scale[(scale.index(rows[1]["level"]) + 3) % len(scale)]
        second = os.path.join(w, "levels.json")
        with open(second, "xb") as fh:
            fh.write(json.dumps(rows).encode("utf-8"))
        found, report = trv.compare_codings(first_levels, first_list, second, first_list, "analyze")
        firsts = [r["level"] for r in json.loads(read(first_levels).decode("utf-8"))]
        seconds = [r["level"] for r in rows]
        n = len(firsts)
        po = sum(a == c for a, c in zip(firsts, seconds)) / n
        pe = sum(firsts.count(k) * seconds.count(k) for k in set(firsts)) / (n * n)
        expect(problems, not found and report["agree"] == n - 2 and abs(report["scale"]["kappa"] - (po - pe) / (1 - pe))
               < 1e-6 and len(report["coded_differently"]) == 2, "two changed codes %s" % report)
        expect(problems, report["agreement_rate_flat_prior"]["posterior"] == "Beta(%d, %d)" % (n - 1, 3),
               "posterior %s" % report["agreement_rate_flat_prior"])
        expect(problems, sum(u["texts"] for u in report["by_unit"].values()) == n, "by unit %s" % report["by_unit"])
        return problems
    run.case("TRV080", "two codings compared: identical ones agree on every text with kappa 1; two changed codes "
             "give the counts, kappa, units and texts an independent count gives", compare)

    def accounting():
        problems = []
        w = run.world("compare-accounting")
        first = write_coding(w, "first", ACCOUNT_FIRST)
        second = write_coding(w, "second", ACCOUNT_SECOND)
        found, report = trv.compare_codings(first[0], first[1], second[0], second[1], "analyze")
        expect(problems, not found, "problems %s" % found)
        if found:
            return problems
        want = independent_accounting(ACCOUNT_FIRST, ACCOUNT_SECOND)
        for key, value in want.items():
            expect(problems, report.get(key) == value, "%s: %s, an independent count gives %s" % (
                key, report.get(key), value))
        expect(problems, report["texts_coded_two_ways"] == [
            {"text": T_ONE, "coding": "first", "levels": ["apply", "analyze"], "entries": 2, "in_both": True}],
            "the text coded two ways is not listed by name with its levels: %s" % report["texts_coded_two_ways"])
        expect(problems, [r["text"] for r in report["coded_differently"]] == [] and report["agree"] == 1,
               "the text coded two ways reached the agreement figures")
        problems += accounting_identity(report)
        _b, fout, _wh = fixture_build(run, "accounting-fixture")
        levels, clist = os.path.join(FIX, "return", "levels.json"), os.path.join(fout, "kit", "coding_items.json")
        fx = trv.compare_codings(levels, clist, levels, clist, "apply")
        expect(problems, not fx[0], "the fixture's coding against itself: %s" % fx[0])
        problems += accounting_identity(fx[1])
        return problems
    run.case("TRV081", "the comparison counts one text once: within a coding, a repeated text with one level counts "
             "once and one with two levels is listed by name, with its levels and its coding, and left out of the "
             "figures; the report accounts for every entry, and its numbers meet the identity", accounting)

    def order():
        problems = []
        w = run.world("compare-order")
        first = write_coding(w, "first", ACCOUNT_FIRST)
        second = write_coding(w, "second", ACCOUNT_SECOND)
        flipped = write_coding(w, "first-reversed", reverse_ids(ACCOUNT_FIRST))
        flipped_second = write_coding(w, "second-reversed", reverse_ids(ACCOUNT_SECOND))
        base = trv.compare_codings(first[0], first[1], second[0], second[1], "analyze")
        for label, (a, b) in (("the first coding's ids reversed", (flipped, second)),
                              ("the second coding's ids reversed", (first, flipped_second)),
                              ("both reversed", (flipped, flipped_second))):
            got = trv.compare_codings(a[0], a[1], b[0], b[1], "analyze")
            expect(problems, got == base, "%s: the report changed" % label)
        return problems
    run.case("TRV082", "the comparison does not depend on the order of the ids: reversing them, in either coding or "
             "both, gives the same report", order)

    def large():
        # review point R1 (mission CURR-TECHNICAL-REVIEW-V02-001): the posterior of the agreement rate for several
        # thousand texts, checked against a reference computed another way (a continued fraction, here)
        problems = []
        w = run.world("compare-large")
        n_texts = 5000
        for share in (0.5, 0.8):
            agree_n = int(n_texts * share)
            first = [("c%05d" % k, "unit-%02d" % (1 + k % 15), "Made-up question number %d of the large case." % k,
                      SCALE[k % len(SCALE)]) for k in range(n_texts)]
            second = [(c, u, t, lv if k < agree_n else SCALE[(SCALE.index(lv) + 1) % len(SCALE)])
                      for k, (c, u, t, lv) in enumerate(first)]
            tag = "%d" % round(share * 100)
            a = write_coding(w, "first-" + tag, first)
            b = write_coding(w, "second-" + tag, second)
            buf = io.StringIO()
            rc = cli.main(["compare-codings", "--first-levels", a[0], "--first-list", a[1], "--second-levels", b[0],
                           "--second-list", b[1], "--split-at", "analyze"], stream=buf)
            doc = json.loads(buf.getvalue())
            expect(problems, rc == 0 and doc["verdict"] == "OK", "%s%%: exit %d, %s" % (tag, rc, doc["problems"]))
            if rc != 0:
                continue
            rep = doc["comparison"]
            post = rep["agreement_rate_flat_prior"]
            pa, pb = agree_n + 1, n_texts - agree_n + 1
            expect(problems, rep["texts_compared"] == n_texts and rep["agree"] == agree_n
                   and post["posterior"] == "Beta(%d, %d)" % (pa, pb), "%s%%: counts %s, %s" % (
                       tag, rep["texts_compared"], post))
            expect(problems, abs(post["mean"] - pa / (pa + pb)) <= 5e-7, "%s%%: the mean %s" % (tag, post["mean"]))
            for got, q in zip(post["central_95"], (0.025, 0.975)):
                ref = reference_beta_quantile(q, pa, pb)
                expect(problems, abs(got - ref) <= 1e-6, "%s%%: the %s quantile is %s; the continued fraction gives "
                       "%.9f" % (tag, q, got, ref))
            firsts, seconds = [r[3] for r in first], [r[3] for r in second]
            po = sum(x == y for x, y in zip(firsts, seconds)) / n_texts
            pe = sum(firsts.count(k) * seconds.count(k) for k in set(firsts)) / (n_texts * n_texts)
            expect(problems, abs(rep["scale"]["kappa"] - round((po - pe) / (1 - pe), 6)) <= 1e-6,
                   "%s%%: kappa %s" % (tag, rep["scale"]["kappa"]))
            try:                      # the 0.1 form of the sum, kept here only to show what R1 repaired
                math.comb(n_texts, agree_n) * 0.5 ** agree_n
                expect(problems, False, "%s%%: the 0.1 form did not overflow at this size" % tag)
            except OverflowError:
                pass
        small = [trv._beta_quantile(q, 15, 6) for q in (0.025, 0.975)]
        expect(problems, all(abs(s - reference_beta_quantile(q, 15, 6)) <= 1e-9 for s, q in zip(small, (0.025, 0.975))),
               "Beta(15, 6), the real comparison's posterior: %s" % small)
        return problems
    run.case("TRV083", "the comparison of two codings of 5,000 texts each, agreeing on 50% and on 80% of them, ends "
             "in a report whose posterior quantiles match a continued-fraction reference to within 1e-6, and whose "
             "counts, mean and kappa match an independent count; the 0.1 sum overflowed at this size (R1)", large)

    def no_shared_message():
        problems = []
        w = run.world("compare-no-shared")
        t_three = "Say which of two summaries a single large value moves."
        first = write_coding(w, "first", [("c01", "unit-01", T_ONE, "apply"), ("c02", "unit-02", T_ONE, "analyze"),
                                          ("c03", "unit-01", t_three, "remember")])
        second = write_coding(w, "second", [("c91", "unit-01", T_ONE, "apply"), ("c92", "unit-01", t_three, "apply"),
                                            ("c93", "unit-01", t_three, "create")])
        found, _report = trv.compare_codings(first[0], first[1], second[0], second[1], "analyze")
        msg = found[0][1] if found else ""
        expect(problems, trv.codes_of(found) == ["CMP_NO_SHARED_TEXT"], "codes %s" % trv.codes_of(found))
        for needle in (T_ONE, "the first coding as apply and analyze", t_three, "the second coding as apply and create"):
            expect(problems, needle in msg, "the message does not name %r: %s" % (needle, msg))
        return problems
    run.case("TRV084", "when every text the two codings share is coded two ways in one of them, CMP_NO_SHARED_TEXT's "
             "message lists those texts, each with its levels and the coding that gave them (review point R4)",
             no_shared_message)

    def command_line():
        problems = []
        b, out, wh = fixture_build(run, "cli")
        trc._copy_tree(os.path.join(FIX, "return"), os.path.join(out, "return"), set())
        for argv, want in ((["check-brief", "--brief", os.path.join(FIX, "brief.yml")], 0),
                           (["check-pins", "--out", out, "--withheld", wh], 0),
                           (["check-return", "--out", out, "--withheld", wh], 0),
                           (["check-return", "--out", out, "--withheld", os.path.join(run.root, "no-such")], 1),
                           (["compare-codings", "--first-levels", os.path.join(out, "return", "levels.json"),
                             "--first-list", os.path.join(out, "kit", "coding_items.json"),
                             "--second-levels", os.path.join(out, "return", "levels.json"),
                             "--second-list", os.path.join(out, "kit", "coding_items.json"), "--split-at", "apply"], 0)):
            buf = io.StringIO()
            rc = cli.main(argv, stream=buf)
            text = buf.getvalue()
            expect(problems, rc == want, "%s exited %d, not %d" % (argv[0], rc, want))
            expect(problems, all(ord(ch) < 128 for ch in text), "%s printed a character outside ASCII" % argv[0])
            expect(problems, json.loads(text)["verdict"] == ("OK" if want == 0 else "PROBLEMS"), argv[0])
        # a wrong command line exits 2, by argparse, and is never a rule code (corrective V01-002)
        for argv in (["build", "--brief", os.path.join(FIX, "brief.yml"), "--out", os.path.join(run.root, "x1"),
                      "--withheld", os.path.join(run.root, "x2")],
                     ["build", "--brief", os.path.join(FIX, "brief.yml"),
                      "--earlier-list", os.path.join(FIX, "lists", "earlier.sha256"),
                      "--later-list", os.path.join(FIX, "lists", "later.sha256"),
                      "--out", os.path.join(run.root, "x1"), "--withheld", os.path.join(run.root, "x2")],
                     ["check-pins"]):
            stderr, sys.stderr = sys.stderr, io.StringIO()
            try:
                code = cli.main(argv, stream=io.StringIO())
            except SystemExit as exc:
                code = exc.code
            finally:
                sys.stderr = stderr
            expect(problems, code == 2, "a wrong command line (%s) exited %r, not 2" % (" ".join(argv[:2]), code))
        return problems
    run.case("TRV085", "the command line: each command runs, prints one ASCII-only JSON document, and exits 0 when "
             "clean and 1 on a problem; a wrong command line exits 2", command_line)


# =====================================================================================================
# the reviewer's mission file, the reference records, the writer's number check and the pointers
# (mission CURR-TECHNICAL-REVIEW-V02-001: RS2, RS8, RS10, RS9)
# =====================================================================================================
def _brief_variant(w, name, base, change):
    data = yaml.safe_load(read(os.path.join(FIX, base)).decode("utf-8"))
    change(data)
    path = os.path.join(w, name)
    _write(path, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    return path


def mission_cases(run):
    def mission_file():
        problems = []
        b, out, wh = fixture_build(run, "mission")
        files = kit_files(out)
        text = files.get("MISSION.md", b"").decode("utf-8")
        pins = files["PINS.sha256"].decode("utf-8")
        expect(problems, " *MISSION.md\n" in pins, "MISSION.md is not pinned")
        brief = b.brief
        needles = [brief["review"]["review_id"], brief["brief_id"], brief["subject"], "`G-001`"]
        needles += ["`%s`" % r["request_id"] for r in brief["requests"]] + ["`%s`" % r["rule_id"] for r in
                                                                          brief["standing_rules"]]
        needles += ["`P1`", "`K1`", "`F-001` and `F-002`", "unit-01 and unit-02", "`remember`", "`create`",
                    "`unclear wording`", "within 3 lines"] + [w.strip() for w in brief["withheld"]]
        needles += ["**Part `%s`." % p for p in brief["parts"]] + ["`return/%s`" % f["name"] for f in
                                                                   json.loads(files["forms.json"])["files"]]
        for needle in needles:
            expect(problems, needle in text, "the mission file does not hold %r" % needle)
        order = [text.index("**Part `%s`." % p) for p in brief["parts"]]
        expect(problems, order == sorted(order), "the parts are not in the brief's order")
        expect(problems, "part `coding` comes first" in text, "the coding is not asked for first")
        expect(problems, "{{" not in text and "}}" not in text, "a mark of the template stands in the mission file")
        expect(problems, "The template of the reviewer" not in text, "a comment of the template was rendered")
        heads = [h for h in json.loads(files["forms.json"])["files"] if h["name"] == "TECHNICAL_REVIEW.md"][0]
        expect(problems, all("%d. %s" % (n + 1, h) in text for n, h in enumerate(heads["headings"])),
               "the report's headings are not listed in order")
        kit = yaml.safe_load(files["KIT.yml"].decode("utf-8"))
        tmpl = read(trv.MISSION_TEMPLATE).decode("utf-8").replace("\r\n", "\n").encode("utf-8")
        expect(problems, kit["mission_file"] == {"file": "MISSION.md", "template": trv.MISSION_TEMPLATE_REL,
                                                 "template_sha256": hashlib.sha256(tmpl).hexdigest()},
               "KIT.yml's mission_file %s" % kit.get("mission_file"))
        expect(problems, "The kit holds %d files, and `kit/PINS.sha256` pins the other %d." % (
            len(files), len(files) - 1) in text, "the count of the kit's files")
        e, eout, _w = fixture_build(run, "mission-edits-only", seed=None, brief="brief.edits-only.yml", form="list")
        etext = read(os.path.join(eout, "kit", "MISSION.md")).decode("utf-8")
        expect(problems, "**Part `coding`." not in etext and "coding_items.json" not in etext,
               "a brief with no coding gave a coding part")
        for label, txt in (("bundle", text), ("list", etext)):
            for hand_only in ("Matt", "Codex", "D:\\", "session"):
                expect(problems, hand_only not in txt, "%s: the mission file names %r, which neither the brief nor "
                       "the kit gives" % (label, hand_only))
        return problems
    run.case("TRV100", "the build writes the reviewer's mission file into the kit, pinned, from the function's one "
             "template, filled only from the brief and the kit: the review and brief ids, every request, rule, "
             "protected-content, fact and carried id, the units, scale and kinds, the withheld list, the parts in the "
             "brief's order with the coding first, the return's files and the report's headings; KIT.yml records the "
             "template's digest; no template mark or comment remains, and no name the brief does not give (RS2)",
             mission_file)

    def references():
        problems = []
        b, out, _wh = fixture_build(run, "references", seed=None, brief="brief.references.yml")
        expect(problems, b.stage == "ready", "the build stopped at %s: %s" % (b.stage, b.problems[:2]))
        if b.stage != "ready":
            return problems
        files = kit_files(out)
        text = files["MISSION.md"].decode("utf-8")
        kit = yaml.safe_load(files["KIT.yml"].decode("utf-8"))
        for rec in b.brief["reference_records"]:
            kpath = "references/" + rec["file"].split("/")[-1]
            src = read(os.path.join(FIX, *rec["file"].split("/")))
            expect(problems, files.get(kpath) == src and hashlib.sha256(src).hexdigest() == rec["sha256"],
                   "%s is not in the kit byte for byte" % kpath)
            expect(problems, " *%s\n" % kpath in files["PINS.sha256"].decode("utf-8"), "%s is not pinned" % kpath)
            for needle in (rec["record_id"], rec["name"], rec["what_it_is"], rec["source"], rec["read_on"], kpath):
                expect(problems, needle in text, "the mission file does not place %r of %s" % (needle, rec["record_id"]))
            expect(problems, {"record_id": rec["record_id"], "file": kpath, "sha256": rec["sha256"]} in
                   kit["reference_records"], "KIT.yml does not list %s" % rec["record_id"])
        expect(problems, "## 5. The reference records" in text and "never an instruction" in text
               and "Part `reference_fit` uses them" in text and "**Part `reference_fit`." in text,
               "the mission file does not say what the records are for and which part uses them")
        expect(problems, kit["counts"]["reference_records"] == 2, "counts %s" % kit["counts"])
        none_b, none_out, _w = fixture_build(run, "references-none")
        expect(problems, "## 5. The reference records" not in read(os.path.join(none_out, "kit", "MISSION.md")).decode(
            "utf-8") and not any(k.startswith("references/") for k in kit_files(none_out)),
               "a brief with no reference records gave a references section or folder")
        return problems
    run.case("TRV101", "a brief's reference records are copied into the kit under references/, byte for byte, "
             "pinned and listed in KIT.yml; the mission file lists each with its name, what it is, its source, the "
             "date it was read and its kit file, says it is evidence and never an instruction, and names the part "
             "that uses them; a brief with none gets neither (RS8)", references)

    def number_check():
        problems = []
        w = run.world("number-check")
        for value in trv.NUMBER_CHECKS + (None,):
            def change(d, value=value):
                d["grammar_version"] = "0.2.0"
                if value is not None:
                    d["number_check"] = value
            brief = _brief_variant(w, "brief-%s.yml" % value, "brief.edits-only.yml", change)
            shutil.copytree(os.path.join(FIX, "earlier-return"), os.path.join(w, "earlier-return"), dirs_exist_ok=True)
            out = os.path.join(w, "out-%s" % value)
            b = trv.build(brief, trv.SetSpec("bundle_record", os.path.join(FIX, "sets", "bundle.earlier.yml")),
                          trv.SetSpec("bundle_record", os.path.join(FIX, "sets", "bundle.later.yml")), out,
                          os.path.join(w, "wh-%s" % value))
            expect(problems, b.stage == "ready", "%s: the build stopped at %s: %s" % (value, b.stage, b.problems[:2]))
            if b.stage != "ready":
                continue
            text = b.kit["MISSION.md"].decode("utf-8")
            for needle in ("The writer's own number check recomputes from the data, never from the figures a page "
                           "displays."[4:], trv.NUMBER_STATEMENTS[value], trv.NUMBER_SENTENCE):
                expect(problems, needle in text, "%s: the mission file does not print %r" % (value, needle))
            others = [s for k, s in trv.NUMBER_STATEMENTS.items() if k != value]
            expect(problems, not any(s in text for s in others), "%s: another statement is printed" % value)
            expect(problems, text.index("The rule:") < text.index(trv.NUMBER_STATEMENTS[value]) <
                   text.index(trv.NUMBER_SENTENCE), "%s: the rule, the statement and the sentence are out of order"
                   % value)
        return problems
    run.case("TRV102", "the writer's number check: for each of the three statements a brief may make, and for none, "
             "the mission file prints the rule in the approved words, the statement (or that the writer made none) "
             "where it says what the writer checked, and the one fixed sentence (RS10)", number_check)

    def pointers():
        problems = []
        w = run.world("pointers")
        early = {"notes/unit-13.qmd": "# Unit 13\n\n## The rule\n\nThe variances add, because each group brings its own "
                                      "variability.\n\nThe rest of unit 13 stays.\n",
                 "notes/unit-15.qmd": "# Unit 15\n\nThe rule that variances add ([Unit 13](unit-13.qmd)).\n\n"
                                      "See [the rule](unit-13.html#the-rule) again.\n\nAs unit 13 shows, in words only.\n\n"
                                      "Another [site](https://example.org/unit-13.qmd) link.\n\n[u13]: unit-13.qmd\n\n"
                                      "<a href=\"unit-13.qmd\">unit 13</a>\n\nA link to [unit 14](unit-14.qmd).\n",
                 "notes/unit-14.qmd": "# Unit 14\n\nA page that only gains text. [Unit 13](unit-13.qmd).\n",
                 "notes/unit-12.qmd": "# Unit 12\n\nAn unchanged page with no link.\n"}
        late = dict(early)
        late["notes/unit-13.qmd"] = "# Unit 13\n\n## The rule\n\nThe rest of unit 13 stays.\n"
        late["notes/unit-14.qmd"] = early["notes/unit-14.qmd"] + "\nOne more sentence.\n"
        for side, files_ in (("earlier", early), ("later", late)):
            lines = []
            for rel, txt in sorted(files_.items()):
                _write(os.path.join(w, side, *rel.split("/")), txt)
                lines.append("%s *%s\n" % (hashlib.sha256(txt.encode("utf-8")).hexdigest(), rel))
            _write(os.path.join(w, side + ".sha256"), "".join(lines))
        brief = _brief_variant(w, "brief.yml", "brief.edits-only.yml", lambda d: (
            d.update(protected_content=[], parts=["edits", "requests", "level_and_order"]), d.pop("earlier_findings")))
        b = trv.build(brief, trv.SetSpec("digest_list", os.path.join(w, "earlier.sha256"), os.path.join(w, "earlier")),
                      trv.SetSpec("digest_list", os.path.join(w, "later.sha256"), os.path.join(w, "later")),
                      os.path.join(w, "out"), os.path.join(w, "wh"))
        expect(problems, b.stage == "ready", "the build stopped at %s: %s" % (b.stage, b.problems[:2]))
        if b.stage != "ready":
            return problems
        got = [(p["file"], p["line"], p["target"], p["links_to"]) for p in b.pointers]
        cut = [e["edit_id"] for e in b.edits if e["path"] == "notes/unit-13.qmd"]
        want = [("after/notes/unit-15.qmd", 3, "unit-13.qmd", "after/notes/unit-13.qmd"),
                ("after/notes/unit-15.qmd", 5, "unit-13.html#the-rule", "after/notes/unit-13.qmd"),
                ("after/notes/unit-15.qmd", 11, "unit-13.qmd", "after/notes/unit-13.qmd"),
                ("after/notes/unit-15.qmd", 13, "unit-13.qmd", "after/notes/unit-13.qmd")]
        expect(problems, got[:4] == want or [g for g in got if "unit-15" in g[0]] == want,
               "the pointers from unit 15 are %s, not %s" % (got, want))
        expect(problems, ("after/notes/unit-14.qmd", 3, "unit-13.qmd", "after/notes/unit-13.qmd") in got,
               "the link from the page that only gained text is not listed")
        expect(problems, not any(g[3] == "after/notes/unit-14.qmd" for g in got),
               "a link to a page that only gained text is listed")
        expect(problems, all(p["edit_ids"] == cut for p in b.pointers) and all(
            p["text"] == late[p["file"][len("after/"):]].split("\n")[p["line"] - 1] for p in b.pointers),
               "a pointer's edits or text")
        files = kit_files(os.path.join(w, "out"))
        expect(problems, json.loads(files["pointers.json"].decode("utf-8")) == b.pointers
               and " *pointers.json\n" in files["PINS.sha256"].decode("utf-8"), "pointers.json is not the list, pinned")
        expect(problems, "lists\n   5 lines." in files["MISSION.md"].decode("utf-8") or
               "5 lines." in files["MISSION.md"].decode("utf-8"), "the mission file does not give the count")
        kit = yaml.safe_load(files["KIT.yml"].decode("utf-8"))
        expect(problems, kit["counts"]["pointers"] == 5, "KIT.yml counts %s pointers" % kit["counts"]["pointers"])
        return problems
    run.case("TRV103", "the list of pointers: for an edit that removes text from unit 13, every line of another file "
             "that links to it, in each form the rule matches (an inline link, a .html link with an anchor, a "
             "reference definition, an href), and none for a link with a scheme, a reference in words or a link to a "
             "page that only gained text; pointers.json is pinned and the mission file gives the count (RS9)",
             pointers)

    def briefs_stay_valid():
        problems = []
        for name in ("brief.yml", "brief.edits-only.yml"):
            _brief, probs = trv.check_brief_file(os.path.join(FIX, name))
            expect(problems, not probs, "%s (grammar 0.1.0) is refused: %s" % (name, probs))
        w = run.world("grammar")
        # mission CURR-TECHNICAL-REVIEW-V03-001: 0.3.0 is now a grammar the function knows, so the grammar it does not
        # know is 0.4.0 here, and the same brief written as 0.3.0 passes like the one written as 0.2.0
        bad = _brief_variant(w, "brief-0.4.yml", "brief.edits-only.yml", lambda d: d.update(grammar_version="0.4.0"))
        shutil.copytree(os.path.join(FIX, "earlier-return"), os.path.join(w, "earlier-return"))
        expect(problems, trv.codes_of(trv.check_brief_file(bad)[1]) == ["BRIEF_VALUE_INVALID"],
               "a brief of grammar 0.4.0: %s" % trv.check_brief_file(bad)[1])
        two = _brief_variant(w, "brief-0.2.yml", "brief.edits-only.yml", lambda d: d.update(grammar_version="0.2.0"))
        expect(problems, not trv.check_brief_file(two)[1], "a 0.1.0 brief written as 0.2.0 is refused")
        three = _brief_variant(w, "brief-0.3.yml", "brief.edits-only.yml", lambda d: d.update(grammar_version="0.3.0"))
        expect(problems, not trv.check_brief_file(three)[1], "a 0.1.0 brief written as 0.3.0 is refused")
        return problems
    run.case("TRV104", "every existing brief stays valid: both committed briefs of grammar 0.1.0 pass, the same "
             "brief under 0.2.0 and under 0.3.0 passes, and a grammar the function does not know is refused",
             briefs_stay_valid)

    def template_line_endings():
        # addendum 1 to mission CURR-TECHNICAL-REVIEW-V02-001: a checkout with core.autocrlf=true and no line-ending
        # rule wrote the template with CRLF, and TRC112 and TRC115, whose ops look for LF line breaks, failed in it.
        # Here a copy of the function's template with CRLF line endings stands for such a checkout.
        problems = []
        w = run.world("template-crlf")
        text, digest, probs = trv.read_template()
        expect(problems, not probs and "\r" not in (text or ""), "the function's template is not read as LF text: %s"
               % probs)
        if probs:
            return problems
        crlf = os.path.join(w, "template.crlf.md")
        _write(crlf, text.replace("\n", "\r\n"))
        raw = read(crlf)
        expect(problems, raw.count(b"\r\n") == text.count("\n") > 100 and not raw.replace(b"\r\n", b"").count(b"\n"),
               "the stand-in does not have CRLF line endings throughout")
        cases = {c["id"]: c for c in trc.load_cases()}
        for cid in ("TRC112", "TRC115"):
            # the class the repair closes: a raw copy of the stand-in, as the harness made one before, does not take
            # the case's first op, so this case can fail
            bare = run.world("template-crlf-raw-%s" % cid)
            os.makedirs(os.path.join(bare, "in"))
            shutil.copyfile(crlf, os.path.join(bare, "in", trc.TEMPLATE_IN_WORLD))
            try:
                trc.apply_op(bare, cases[cid]["ops"][0])
                problems.append("%s: its first op applies to a raw copy of a CRLF template" % cid)
            except trc.CaseError:
                pass
        put = os.path.join(w, "put.md")
        trc.put_template(crlf, put)
        expect(problems, read(put) == text.encode("utf-8"),
               "the harness's copy of a CRLF template is not the build's reading of it, byte for byte")
        expect(problems, trv.read_template(crlf)[1] == digest, "the build reads a CRLF template to another digest")
        root = run.world("template-crlf-cases")
        for cid in ("TRC112", "TRC115"):
            neg, twin = trc.run_case(cases[cid], root, template_source=crlf)
            ok, detail = trc.case_verdict(cases[cid], neg, twin)
            expect(problems, ok, "%s, its worlds' template made from a CRLF file: %s" % (cid, detail))
        copies = [os.path.join(d, n) for d, _s, names in os.walk(root) for n in names if n == trc.TEMPLATE_IN_WORLD]
        expect(problems, len(copies) == 4 and not any(b"\r" in read(p) for p in copies),
               "the case worlds hold %d copies of the template, %d of them with a CR" % (
                   len(copies), sum(b"\r" in read(p) for p in copies)))
        return problems
    run.case("TRV105", "no committed case depends on the line endings a checkout gives the template: from a copy "
             "of the function's template with CRLF line endings, a raw copy does not take the first op of TRC112 or "
             "of TRC115, the harness's copy is the build's reading of it byte for byte, and TRC112 and TRC115 give "
             "their verdicts, negative and twin, with every world's copy LF (addendum 1)", template_line_endings)

    def pointers_to_removed():
        # R3 (mission CURR-TECHNICAL-REVIEW-V03-001): the list of pointers also names each line of the later set that
        # links to a file the change removed; the twin keeps the two files, and its list holds the other row alone
        problems = []
        w = run.world("pointers-removed")
        early = {"notes/unit-13.qmd": "# Unit 13\n\n## The rule\n\nThe variances add.\n",
                 "notes/unit-15.qmd": "# Unit 15\n\nThe rule ([Unit 13](unit-13.qmd)).\n\nSee [the rule](unit-13.html#the-"
                                      "rule).\n\nAs unit 13 shows, in words only.\n\nA [site](https://example.org/unit-13"
                                      ".qmd) link.\n\n[u13]: unit-13.qmd\n\n<a href=\"unit-13.qmd\">unit 13</a>\n\n"
                                      "![A figure](../assets/unit-13/plot.svg)\n\nNext [unit 14](unit-14.qmd).\n",
                 "notes/unit-14.qmd": "# Unit 14\n\nA page that changes. [Unit 13](unit-13.qmd).\n\nOld sentence.\n",
                 "assets/unit-13/plot.svg": "<svg xmlns=\"http://www.w3.org/2000/svg\"/>\n"}
        late = {k: v for k, v in early.items() if k not in ("notes/unit-13.qmd", "assets/unit-13/plot.svg")}
        late["notes/unit-14.qmd"] = early["notes/unit-14.qmd"].replace("Old sentence.", "New sentence.")
        kept = dict(early, **{"notes/unit-14.qmd": late["notes/unit-14.qmd"]})
        brief = _brief_variant(w, "brief.yml", "brief.edits-only.yml", lambda d: (
            d.update(protected_content=[], parts=["edits", "requests", "level_and_order"]), d.pop("earlier_findings")))

        def build(name, later):
            for side, files_ in (("earlier-" + name, early), ("later-" + name, later)):
                lines = []
                for rel, txt in sorted(files_.items()):
                    _write(os.path.join(w, side, *rel.split("/")), txt)
                    lines.append("%s *%s\n" % (hashlib.sha256(txt.encode("utf-8")).hexdigest(), rel))
                _write(os.path.join(w, side + ".sha256"), "".join(lines))
            return trv.build(brief, trv.SetSpec("digest_list", os.path.join(w, "earlier-%s.sha256" % name),
                                                os.path.join(w, "earlier-" + name)),
                             trv.SetSpec("digest_list", os.path.join(w, "later-%s.sha256" % name),
                                         os.path.join(w, "later-" + name)),
                             os.path.join(w, "out-" + name), os.path.join(w, "wh-" + name))
        b, t = build("removed", late), build("kept", kept)
        expect(problems, b.stage == "ready" and t.stage == "ready", "a build stopped: %s %s / %s %s" % (
            b.stage, b.problems[:1], t.stage, t.problems[:1]))
        if b.stage != "ready" or t.stage != "ready":
            return problems
        got = [(p["pointer_id"], p["file"], p["line"], p["target"], p["links_to"]) for p in b.pointers]
        lost = ("p001", "after/notes/unit-15.qmd", 17, "unit-14.qmd", "after/notes/unit-14.qmd")
        want = [lost,
                ("p002", "after/notes/unit-14.qmd", 3, "unit-13.qmd", "before/notes/unit-13.qmd"),
                ("p003", "after/notes/unit-15.qmd", 3, "unit-13.qmd", "before/notes/unit-13.qmd"),
                ("p004", "after/notes/unit-15.qmd", 5, "unit-13.html#the-rule", "before/notes/unit-13.qmd"),
                ("p005", "after/notes/unit-15.qmd", 11, "unit-13.qmd", "before/notes/unit-13.qmd"),
                ("p006", "after/notes/unit-15.qmd", 13, "unit-13.qmd", "before/notes/unit-13.qmd"),
                ("p007", "after/notes/unit-15.qmd", 15, "../assets/unit-13/plot.svg", "before/assets/unit-13/plot.svg")]
        expect(problems, got == want, "the pointers are %s, not %s" % (got, want))
        removal = {e["path"]: e["edit_id"] for e in b.edits if e["kind"] == trv.KIND_REMOVED}
        files = kit_files(os.path.join(w, "out-removed"))
        expect(problems, all(p["edit_ids"] == [removal[p["links_to"][len("before/"):]]] and
                             files.get(p["links_to"]) == early[p["links_to"][len("before/"):]].encode("utf-8")
                             for p in b.pointers[1:]),
               "a row for a removed file does not name the edit that removed it, or the file as it stood")
        text = files["MISSION.md"].decode("utf-8")
        expect(problems, "Of these, 6 link to a file the change removed" in text and "each points at a file that is "
               "gone" in text and "(7, 6 of them to a file the change removed)" in text,
               "the mission file does not tell the reviewer of the six lines")
        tgot = [(p["pointer_id"], p["file"], p["line"], p["target"], p["links_to"]) for p in t.pointers]
        ttext = t.kit["MISSION.md"].decode("utf-8")
        expect(problems, tgot == [lost] and "link to a file the change removed" not in ttext,
               "the twin, which removes no file: %s" % tgot)
        return problems
    run.case("TRV124", "the lines that link to a removed file (R3): for each file of the earlier set the change "
             "removed, the list of pointers names each line of a later file that links to it, in each form the rule "
             "matches (an inline link, a .html link with an anchor, a reference definition, an href, an image), with "
             "the file as it stood under before/ and the edit that removed it, after the rows of 0.2.0, whose ids stay; "
             "none for a link with a scheme or a reference in words; the mission file tells the reviewer of them; its "
             "twin, which removes no file, lists the other row alone", pointers_to_removed)


# =====================================================================================================
# the findings ledger, the closing of a finding, the decision list and the carry; a finding's place
# (mission CURR-TECHNICAL-REVIEW-V02-001: RS3, RS4, RS5, RS8)
# =====================================================================================================
LEDGER_DIR = "L"


def ledger_world(run, name, extra_kit=None):
    w = run.world(name)
    os.makedirs(os.path.join(w, "in"))
    for item in trc.INPUTS:
        src, dst = os.path.join(FIX, item), os.path.join(w, "in", item)
        (shutil.copytree if os.path.isdir(src) else shutil.copyfile)(src, dst)
    trc.build_ledger_kits(w, None, extra_kit)
    return w


def revision_bytes(folder):
    return {n: read(os.path.join(folder, n)) for n in sorted(os.listdir(folder))}


def independent_dispositions(entries):
    """The dispositions, counted here a second way: for each finding, its own entries in order, folded."""
    out = {}
    for e in entries:
        if e["entry_kind"] == "finding":
            out[e["finding_id"]] = None
    for fid in out:
        state = "open"
        for e in entries:
            kind = e["entry_kind"]
            if kind == "human_answer" and fid in e["finding_ids"]:
                state = e["disposition"]
            elif kind == "change_linked" and fid in e["finding_ids"] and state == "selected":
                state = "changed"
            elif kind == "recheck" and e["finding_id"] == fid:
                state = "resolved" if (e["judgment"], e["new_problem"]) == ("resolved", False) else "open"
        out[fid] = state
    return out


def ledger_cases(run):
    def chain():
        problems = []
        w = ledger_world(run, "ledger-chain")
        folder = os.path.join(w, LEDGER_DIR)
        seen, prefix_lines = {}, []
        for step in trc.ledger_script({}):
            probs, res = trc.run_ledger_step(w, step)
            expect(problems, not probs, "%s: %s" % (step["cmd"], probs[:2]))
            if not os.path.isdir(folder):
                continue
            now = revision_bytes(folder)
            for name, data in seen.items():
                expect(problems, now.get(name) == data, "%s: %s was rewritten or removed" % (step["cmd"], name))
            new = sorted(set(now) - set(seen))
            expect(problems, len(new) == (1 if step["cmd"] not in ("decisions", "carry") else 0),
                   "%s wrote %s" % (step["cmd"], new))
            for name in new:
                lines = now[name].decode("utf-8").split("\n")[1:-1]
                expect(problems, lines[:len(prefix_lines)] == prefix_lines and len(lines) > len(prefix_lines),
                       "%s does not hold the entry lines of the revision before it, byte for byte" % name)
                prefix_lines = lines
            seen = now
        found, summary = trv.check_ledger(folder)
        expect(problems, not found, "the ledger does not check: %s" % found[:2])
        want = {"F-001": "resolved", "F-002": "open", "F-003": "rejected", "F-004": "closed_without_recheck",
                "F-005": "open", "G-001": "open"}
        expect(problems, summary.get("dispositions") == want, "dispositions %s" % summary.get("dispositions"))
        revs, _p = trv.read_ledger(folder)
        last = revs[-1].entries
        for e in last:
            expect(problems, e["made_by"]["role"] in trv.ROLES and e["made_by"]["name"] and e["made_on"][:4] == "2026"
                   and e["recorded_by"] and e["recorded_on"], "%s does not say who made it and when" % e["entry_id"])
        k1_pins = hashlib.sha256(read(os.path.join(w, "k1", "kit", "PINS.sha256"))).hexdigest()
        k1_manifest = hashlib.sha256(read(os.path.join(w, "k1", "return", "manifest.json"))).hexdigest()
        firsts = [e for e in last if e["entry_kind"] == "finding" and e["review_id"] == "SYN-1010-TECH-REVIEW-001"]
        expect(problems, len(firsts) == 5 and all(e["kit_pins_sha256"] == k1_pins and e["return_manifest_sha256"] ==
                                                  k1_manifest for e in firsts),
               "the first review's findings do not cite its kit's pins and its return's manifest")
        returned = json.loads(read(os.path.join(FIX, "ledger", "return-first", "findings.json")).decode("utf-8"))
        expect(problems, [e["returned"] for e in firsts] == returned and [e["returned_key_order"] for e in firsts] ==
               [list(r) for r in returned], "a finding is not held exactly as returned")
        answers = [e for e in last if e["entry_kind"] == "human_answer"]
        record = read(os.path.join(w, "in", "ledger", "decisions.md"))
        expect(problems, len(answers) == 3 and all(
            e["made_by"] == {"role": "human", "name": trc.LEDGER_DECIDER} and e["record"]["sha256"] ==
            hashlib.sha256(record).hexdigest() and e["words"] in record.decode("utf-8") for e in answers),
               "a human answer is not the decider's words, verbatim, with its record's digest")
        by_rev = {r.n: r.header["dispositions"] for r in revs}
        expect(problems, by_rev[6].get("F-001") == "changed" and by_rev[7].get("F-001") == "changed"
               and by_rev[8].get("F-001") == "resolved", "F-001 by revision: %s" % {n: d.get("F-001") for n, d in
                                                                                   by_rev.items()})
        return problems
    run.case("TRV110", "the ledger on two made-up reviews: each command writes the next revision, which holds every "
             "entry line of the one before it byte for byte and adds; no revision is rewritten or removed; the "
             "check passes; every entry says who made it and when; findings are held exactly as returned and cite "
             "their kit's pins and their return's manifest; human answers are the decider's words, verbatim (RS3)",
             chain)

    def closing():
        problems = []

        def run_entries(spec):
            entries = []
            for n, (kind, extra) in enumerate(spec):
                e = {"entry_id": "L%04d" % (n + 1), "entry_kind": kind}
                e.update(extra)
                entries.append(e)
            return trv.derive_dispositions(entries)[0]["X-001"]
        found = ("finding", {"finding_id": "X-001"})
        sel = ("human_answer", {"finding_ids": ["X-001"], "disposition": "selected", "reading": None})
        change = ("change_linked", {"finding_ids": ["X-001"]})

        def recheck(judgment, new_problem=False):
            return ("recheck", {"finding_id": "X-001", "judgment": judgment, "new_problem": new_problem})
        table = (
            ("a finding entered", [found], "open"),
            ("a change with no decision closes nothing", [found, change], "open"),
            ("the decider chose a change", [found, sel], "selected"),
            ("a change linked after his choice", [found, sel, change], "changed"),
            ("a recheck that judges it resolved", [found, sel, change, recheck("resolved")], "resolved"),
            ("resolved, but with a new problem", [found, sel, change, recheck("resolved", True)], "open"),
            ("partly resolved", [found, sel, change, recheck("partly resolved")], "open"),
            ("not resolved", [found, sel, change, recheck("not resolved")], "open"),
            ("his words decide no change", [found, ("human_answer", {"finding_ids": ["X-001"],
                                                                     "disposition": "rejected"})], "rejected"),
            ("his words close it without a recheck", [found, sel, change, ("human_answer", {
                "finding_ids": ["X-001"], "disposition": "closed_without_recheck"})], "closed_without_recheck"),
            ("a reading is never the decision", [found, ("human_answer", {
                "finding_ids": ["X-001"], "disposition": "selected", "reading": "the session reads this as closing it"}),
                change], "changed"),
            ("a recommendation decides nothing", [found, sel, change, ("recommendation", {
                "finding_ids": ["X-001"], "recommendation": "close it"})], "changed"),
            ("a recheck may resolve a finding not yet decided", [found, recheck("resolved")], "resolved"),
        )
        for label, spec, want in table:
            got = run_entries(spec)
            expect(problems, got == want, "%s: %s, not %s" % (label, got, want))
        w = ledger_world(run, "ledger-closing")
        for step in trc.ledger_script({})[:3]:
            trc.run_ledger_step(w, step)
        probs, _r = trc.run_ledger_step(w, dict(trc.ledger_steps()[2], disposition="resolved"))
        expect(problems, trv.codes_of(probs) == ["LEDGER_VALUE_INVALID"], "a human answer set resolved: %s" % probs)
        return problems
    run.case("TRV111", "the closing rule: a finding is resolved only by a later review's recheck that judges it "
             "resolved with no new problem, and closed without a recheck only by the decider's words; a change alone, "
             "a reading, a recommendation, or a recheck of partly or not resolved or with a new problem closes "
             "nothing; a human answer cannot set resolved (RS4)", closing)

    def recomputed():
        problems = []
        w = ledger_world(run, "ledger-derivation")
        for step in trc.ledger_script({}):
            trc.run_ledger_step(w, step)
        revs, probs = trv.read_ledger(os.path.join(w, LEDGER_DIR))
        expect(problems, not probs, "the ledger does not check: %s" % probs[:2])
        for r in revs:
            expect(problems, r.header["dispositions"] == independent_dispositions(r.entries),
                   "r%d: the header's dispositions differ from a second, independent derivation" % r.n)
        return problems
    run.case("TRV112", "one derivation gives each finding's disposition, and a second derivation written here "
             "another way gives the same for every revision of the made-up ledger; the check computes it again and "
             "refuses a header that differs (TRC126) (RS4)", recomputed)

    def decision_list():
        problems = []
        w = ledger_world(run, "ledger-decisions")
        for step in trc.ledger_script({}):
            trc.run_ledger_step(w, step)
        text = read(os.path.join(w, "L-out", "DECISIONS.md")).decode("utf-8")
        revs, _p = trv.read_ledger(os.path.join(w, LEDGER_DIR))
        expect(problems, text == trv.render_decisions(revs[-1]), "the file is not the list the ledger gives")
        items = re.findall(r"^## (\d+)\. ([A-Z]-\d{3}) ", text, re.M)
        expect(problems, items == [("1", "F-002"), ("2", "F-005"), ("3", "G-001")], "the items are %s" % items)
        for fid in ("F-001", "F-003", "F-004"):
            expect(problems, "## " not in text.split(fid)[0][-8:] and "%s (" % fid not in text,
                   "%s, which waits on nobody, is on the list" % fid)
        blocks = re.split(r"^## \d+\. ", text, flags=re.M)[1:]
        for block in blocks:
            for head in ("**Where:**", "**What is wrong:**", "**The reviewer's proposal:**", "**What has been done:**",
                         "**The question:**"):
                expect(problems, head in block, "an item lacks %s: %s" % (head, block[:40]))
        expect(problems, "**The quote:**" in blocks[0] and "**The quote:**" not in blocks[1]
               and "something the course does not have" in blocks[1], "the places of F-002 and F-005")
        expect(problems, "partly resolved. What is to be done now" in blocks[0], "F-002's question after its recheck")
        expect(problems, "Recommendation of the orchestrating session" in blocks[2] and "not a decision" in blocks[2]
               and "Recommendation" not in blocks[0], "the recommendation stands only where one is recorded")
        tail = text.split("## Findings by disposition", 1)[-1]
        for d, n in (("open", 3), ("resolved", 1), ("rejected", 1), ("closed_without_recheck", 1), ("all", 6)):
            expect(problems, "| %s | %d |" % (d, n) in tail, "the count of %s" % d)
        probs, _r = trc.run_ledger_step(w, {"cmd": "decisions", "write": "L-out/DECISIONS.md"})
        expect(problems, trv.codes_of(probs) == ["LEDGER_OUTPUT_EXISTS"], "the list was written over: %s" % probs)
        return problems
    run.case("TRV113", "the decision list from the ledger: numbered, one item per finding that waits on the decider "
             "(here F-002, reopened by its recheck; F-005, about something absent; G-001, with a recommendation), "
             "each with its place and quote, what is wrong, the proposal, what has been done, the question and the "
             "recommendation when one is recorded; nothing else; the count in each disposition at the end (RS5)",
             decision_list)

    def carry():
        problems = []
        w = ledger_world(run, "ledger-carry")
        steps = trc.ledger_script({})[:9]
        rec = "in/ledger/decisions.md"
        steps += [dict(trc.ledger_steps()[2], findings=["F-002"]),
                  dict(trc.ledger_steps()[2], findings=["F-005"], said_on="2026-01-09"),
                  {"cmd": "change", "findings": ["F-002", "F-005"], "changes": [rec], "date": "2026-01-09"},
                  {"cmd": "carry", "write": "L-out/carry.json"}]
        for step in steps:
            probs, res = trc.run_ledger_step(w, step)
            expect(problems, not probs, "%s: %s" % (step["cmd"], probs[:2]))
        rows = json.loads(read(os.path.join(w, "L-out", "carry.json")).decode("utf-8"))
        returned = {r["finding_id"]: r for r in json.loads(read(os.path.join(
            FIX, "ledger", "return-first", "findings.json")).decode("utf-8"))}
        # mission CURR-TECHNICAL-REVIEW-V03-001 adds one key at the end of each carried finding, the set it was found
        # in (`found_in`): here the first kit's later set, the earlier set's digest list
        k1_later = yaml.safe_load(read(os.path.join(w, "k1", "kit", "KIT.yml")).decode("utf-8"))["sets"]["later"]
        want_in = {"form": k1_later["form"], "bundle_id": k1_later["bundle_id"], "sha256": k1_later["sha256"],
                   "files": k1_later["files"], "file_prefix": "after/"}
        expect(problems, [r["finding_id"] for r in rows] == ["F-002", "F-005"] and all(
            {k: v for k, v in r.items() if k != "found_in"} == returned[r["finding_id"]]
            and list(r) == list(returned[r["finding_id"]]) + ["found_in"] and r["found_in"] == want_in
            and list(r["found_in"]) == list(trv.FOUND_IN_KEYS) for r in rows),
               "the carry is %s, not F-002 and F-005 exactly as returned, each with the set it was found in" % [
                   r.get("finding_id") for r in rows])
        digest = hashlib.sha256(read(os.path.join(w, "L-out", "carry.json"))).hexdigest()
        brief = _brief_variant(w, "next-brief.yml", "brief.edits-only.yml", lambda d: d.update(
            grammar_version="0.2.0", earlier_findings={"path": "L-out/carry.json", "sha256": digest,
                                                       "carry": ["F-002", "F-005"], "strip_prefix": "after/"}))
        b = trv.build(brief, trv.SetSpec("bundle_record", os.path.join(FIX, "sets", "bundle.earlier.yml")),
                      trv.SetSpec("bundle_record", os.path.join(FIX, "sets", "bundle.later.yml")),
                      os.path.join(w, "next-out"), os.path.join(w, "next-wh"))
        expect(problems, b.stage == "ready", "a next brief that carries them does not build: %s %s" % (
            b.stage, b.problems[:2]))
        return problems
    run.case("TRV114", "the ledger feeds the next review: the carry holds each finding changed and not yet "
             "rechecked (one on a line, one about something absent), each exactly as returned, with the set it was "
             "found in since 0.3.0, and a next brief that carries that file builds (RS3, RS8)", carry)

    def places():
        problems = []
        b, out, wh = fixture_build(run, "places-rs8")
        trc._copy_tree(os.path.join(FIX, "return"), os.path.join(out, "return"), set())
        ret = os.path.join(out, "return")
        good = json.loads(read(os.path.join(ret, "findings.json")).decode("utf-8"))[0]
        page_file = "after/notes/unit-02.qmd"
        shapes = (
            ("a whole page", dict(good, place="page", file=page_file, line=None, quote=None, edit_id=None), []),
            ("several pages", dict(good, place="pages", file=[page_file, "after/notes/unit-03.qmd"], line=None,
                                   quote=None, edit_id=None), []),
            ("something absent", dict(good, place="absent", file=None, line=None, quote=None, unit=None, edit_id=None,
                                      kind="absent from the course"), []),
            ("a page with a line", dict(good, place="page", file=page_file, quote=None, edit_id=None), ["RET_PLACE"]),
            ("pages that are one file", dict(good, place="pages", file=[page_file], line=None, quote=None,
                                             edit_id=None), ["RET_PLACE"]),
            ("pages that name one file twice", dict(good, place="pages", file=[page_file, page_file], line=None,
                                                    quote=None, edit_id=None), ["RET_PLACE"]),
            ("something absent with a file", dict(good, place="absent", line=None, quote=None, edit_id=None),
             ["RET_PLACE"]),
            ("a line with no quote", dict(good, quote=None), ["RET_PLACE"]),
            ("a page that is not in the kit", dict(good, place="page", file="after/notes/unit-09.qmd", line=None,
                                                   quote=None, edit_id=None), ["RET_QUOTE_FILE"]),
            ("a place that is not one of the four", dict(good, place="chapter"), ["RET_VALUE"]),
        )
        for label, row, want in shapes:
            _write(os.path.join(ret, "findings.json"), json.dumps([row], indent=1) + "\n")
            checks = json.loads(read(os.path.join(FIX, "return", "edit_checks.json")).decode("utf-8"))
            if row.get("edit_id") is None:
                for c in checks:
                    if "G-001" in c["finding_ids"]:
                        c["finding_ids"], c["result"] = [], "no finding"
                corrections = json.loads(read(os.path.join(FIX, "return", "corrections.json")).decode("utf-8"))
                for c in corrections:
                    if "G-001" in c["finding_ids"]:
                        c["finding_ids"] = ["G-001"]
                _write(os.path.join(ret, "corrections.json"), json.dumps(corrections, indent=1) + "\n")
            _write(os.path.join(ret, "edit_checks.json"), json.dumps(checks, indent=1) + "\n")
            _remanifest(ret)
            got = trv.codes_of(trv.check_return(out, wh)[0])
            expect(problems, got == want, "%s: %s, not %s" % (label, got, want or "clean"))
        return problems
    run.case("TRV115", "a finding need not be about an edit: a return whose finding stands on a whole page, on "
             "several pages or nowhere (something absent) passes the check; a place that disagrees with its file, "
             "line and quote is refused under RET_PLACE, and a page that is not a pinned file under RET_QUOTE_FILE "
             "(RS8)", places)

    def commands():
        problems = []
        w = ledger_world(run, "ledger-cli")
        led = os.path.join(w, LEDGER_DIR)
        rec = os.path.join(w, "in", "ledger", "decisions.md")
        common = ["--recorded-by", "the validator", "--recorded-on", "2026-01-10"]
        runs = (
            ["ledger-start", "--ledger", led, "--ledger-id", "trl-syn-1010-cli", "--subject", "the made-up course",
             "--decider", trc.LEDGER_DECIDER] + common,
            ["ledger-add-return", "--ledger", led, "--out", os.path.join(w, "k1"), "--withheld",
             os.path.join(w, "k1-wh"), "--returned-on", "2026-01-04"] + common,
            ["ledger-human-answer", "--ledger", led, "--findings", "F-001,F-002", "--words",
             "make both corrections in unit 1", "--said-by", trc.LEDGER_DECIDER, "--said-on", "2026-01-05", "--record",
             rec, "--place", "item 1", "--answered", "correct F-001 and F-002 as proposed", "--answered-place",
             "item 1", "--disposition", "selected"] + common,
            ["ledger-link-change", "--ledger", led, "--findings", "F-001,F-002", "--change",
             os.path.join(w, "in", "sets", "bundle.later.yml"), "--changed-on", "2026-01-06"] + common,
            ["ledger-add-return", "--ledger", led, "--out", os.path.join(w, "k2"), "--withheld",
             os.path.join(w, "k2-wh"), "--returned-on", "2026-01-08"] + common,
            ["ledger-recheck", "--ledger", led, "--out", os.path.join(w, "k2"), "--withheld",
             os.path.join(w, "k2-wh"), "--returned-on", "2026-01-08"] + common,
            ["ledger-recommend", "--ledger", led, "--findings", "G-001", "--recommendation", "keep it",
             "--made-on", "2026-01-09"] + common,
            ["ledger-check", "--ledger", led],
            ["ledger-decisions", "--ledger", led, "--write", os.path.join(w, "L-out", "DECISIONS.md")],
            ["ledger-carry", "--ledger", led, "--write", os.path.join(w, "L-out", "carry.json")],
        )
        before = {}
        for argv in runs:
            buf = io.StringIO()
            rc = cli.main(argv, stream=buf)
            out_text = buf.getvalue()
            expect(problems, rc == 0 and json.loads(out_text)["verdict"] == "OK" and all(ord(c) < 128 for c in out_text),
                   "%s exited %d: %s" % (argv[0], rc, out_text[:300]))
            now = revision_bytes(led) if os.path.isdir(led) else {}
            expect(problems, all(now.get(k) == v for k, v in before.items()), "%s rewrote a revision" % argv[0])
            before = now
        rc, codes, wrong = _run_command(trc.main, ["--ledger", led])
        expect(problems, rc == 0 and codes == [] and not wrong, "the check's --ledger mode: %s %s %s" % (rc, codes, wrong))
        stderr, sys.stderr = sys.stderr, io.StringIO()
        try:
            code = cli.main(["ledger-human-answer", "--ledger", led], stream=io.StringIO())
        except SystemExit as exc:
            code = exc.code
        finally:
            sys.stderr = stderr
        expect(problems, code == 2, "a wrong ledger command line exited %r, not 2" % code)
        return problems
    run.case("TRV116", "the ledger's commands through the command line: each runs, prints one ASCII-only JSON "
             "document and exits 0; none rewrites a revision; the check's --ledger mode agrees; a wrong command line "
             "exits 2", commands)
    ledger_cases_v03(run)


# =====================================================================================================
# mission CURR-TECHNICAL-REVIEW-V03-001: the recheck tied to what the kit carried (R1), the carry by name, the carry
# across sets (R5), the set the ledger knows for each finding, and the ledgers of 0.2.0
# =====================================================================================================
def _steps_until(n):
    return trc.ledger_script({})[:n]


def _write_revision(folder, last, new_entries, grammar=None):
    """A revision written here, not by a command: the one after `last` (a LedgerRevision), holding its entry lines
    and the new entries, with the header the derivation gives, in the ledger's canonical form."""
    entries = list(last.entries) + new_entries
    for k, e in enumerate(new_entries):
        e["entry_id"] = "L%04d" % (len(last.entries) + k + 1)
    header = {"schema_type": trv.LEDGER_SCHEMA, "grammar_version": grammar or last.header["grammar_version"],
              "ledger_id": last.header["ledger_id"], "revision": last.n + 1,
              "previous": {"file": last.name, "sha256": hashlib.sha256(last.raw).hexdigest()},
              "entries": len(entries), "dispositions": trv.derive_dispositions(entries)[0]}
    lines = [trv.canonical(header)] + list(last.lines) + [trv.canonical(e) for e in new_entries]
    name = trv.revision_name(last.header["ledger_id"], last.n + 1)
    with open(os.path.join(folder, name), "xb") as fh:
        fh.write(("\n".join(lines) + "\n").encode("utf-8"))
    return name


def ledger_cases_v03(run):
    def recheck_carried():
        problems = []
        w = ledger_world(run, "ledger-r1", extra_kit={"name": "k2h", "brief": "brief.yml"})
        folder = os.path.join(w, LEDGER_DIR)
        for step in _steps_until(7):
            probs, _r = trc.run_ledger_step(w, step)
            expect(problems, not probs, "%s: %s" % (step["cmd"], probs[:2]))
        before = revision_bytes(folder)
        probs, _r = trc.run_ledger_step(w, dict(trc.ledger_steps()[7], kit="k2h"))
        expect(problems, trv.codes_of(probs) == ["LEDGER_RECHECK_NOT_CARRIED"] and len(probs) == 2 and all(
            "in another form" in m for _c, m in probs) and "F-001" in probs[0][1] and "F-002" in probs[1][1],
               "the recheck from a kit that carried the hand-made forms: %s" % probs)
        expect(problems, revision_bytes(folder) == before, "a refused recheck wrote or changed a revision")
        probs, res = trc.run_ledger_step(w, trc.ledger_steps()[7])
        expect(problems, not probs and len(revision_bytes(folder)) == len(before) + 1,
               "the recheck from k2, which carried the ledger's carry, was not taken: %s" % probs)
        revs, _p = trv.read_ledger(folder)
        carried = {r["finding_id"]: r for r in json.loads(read(os.path.join(w, "k2", "kit", "earlier-findings.json")))}
        known = {e["finding_id"]: e for e in revs[-1].entries if e["entry_kind"] == "finding"}
        for e in [e for e in revs[-1].entries if e["entry_kind"] == "recheck"]:
            expect(problems, e["carried_sha256"] == trv.carried_digest(carried[e["finding_id"]]) ==
                   trv.carried_digest(trv.carry_object(known[e["finding_id"]])),
                   "%s: the recheck's carried digest is not that of the object the kit carried and the ledger carries"
                   % e["finding_id"])
        # the check holds a recheck to it as well: a revision written here with a recheck of F-002 whose carried
        # digest is not the ledger's own is refused by the check, under the same code
        tampered = os.path.join(w, "L-tampered")
        shutil.copytree(folder, tampered)
        rec = dict([e for e in revs[-1].entries if e["entry_kind"] == "recheck"][-1])
        rec["carried_sha256"] = "0" * 64
        _write_revision(tampered, revs[-1], [rec])
        found, _s = trv.check_ledger(tampered)
        expect(problems, trv.codes_of(found) == ["LEDGER_RECHECK_NOT_CARRIED"],
               "a recheck whose carried digest is not the ledger's own: %s" % found)
        return problems
    run.case("TRV117", "a recheck is taken only for a finding that the review's kit carried exactly as the ledger "
             "holds it (R1): from a kit that carried F-001 and F-002 in other forms it is refused for each, and nothing "
             "is written; from the kit that carried the ledger's carry it is taken, and each recheck entry holds the "
             "digest of the object the kit carried, which is the ledger's own; a revision whose recheck names another "
             "digest is refused by the check", recheck_carried)

    def carry_by_name():
        problems = []
        w = ledger_world(run, "ledger-carry-names")
        for step in _steps_until(6):
            trc.run_ledger_step(w, step)
        runs = ((["F-001", "F-002"], "named.json"), (None, "all.json"), (["F-001"], "one.json"),
                (["F-003"], "rejected.json"), (["F-099"], "unknown.json"), ([], "none.json"))
        got = {}
        for ids, name in runs:
            got[name] = (trv.codes_of(trv.ledger_carry(os.path.join(w, LEDGER_DIR), os.path.join(w, "L-out", name),
                                                       ids)[0]), os.path.exists(os.path.join(w, "L-out", name)))
        fixture = read(os.path.join(FIX, "ledger", "carry-second.json"))
        expect(problems, got["named.json"] == ([], True) and read(os.path.join(w, "L-out", "named.json")) == fixture,
               "the carry of F-001 and F-002 is not the committed ledger/carry-second.json, byte for byte")
        expect(problems, got["all.json"] == ([], True) and read(os.path.join(w, "L-out", "all.json")) == fixture,
               "the carry of every waiting finding is not F-001 and F-002")
        one = json.loads(read(os.path.join(w, "L-out", "one.json")))
        expect(problems, got["one.json"] == ([], True) and [r["finding_id"] for r in one] == ["F-001"],
               "the carry of F-001 alone: %s" % (got["one.json"],))
        for name, code in (("rejected.json", "LEDGER_CARRY_NOT_WAITING"), ("unknown.json", "LEDGER_UNKNOWN_FINDING"),
                           ("none.json", "LEDGER_VALUE_INVALID")):
            expect(problems, got[name] == ([code], False), "%s: %s, not %s with no file" % (name, got[name], code))
        buf = io.StringIO()
        rc = cli.main(["ledger-carry", "--ledger", os.path.join(w, LEDGER_DIR), "--write",
                       os.path.join(w, "L-out", "cli.json"), "--findings", "F-002"], stream=buf)
        expect(problems, rc == 0 and json.loads(buf.getvalue())["ledger"]["carry"] == ["F-002"],
               "ledger-carry --findings F-002 through the command line: %s" % buf.getvalue()[:200])
        return problems
    run.case("TRV118", "the carry may name its findings: named, it carries those (F-001 and F-002 give the committed "
             "ledger/carry-second.json byte for byte, and F-001 alone gives F-001); given none, every finding that "
             "waits for a recheck; a named finding that does not wait, one the ledger does not hold, and an empty list "
             "are refused and write nothing", carry_by_name)

    def carry_across_sets():
        problems = []
        w = run.world("carry-across-sets")
        shutil.copytree(FIX, os.path.join(w, "in"))
        i = os.path.join(w, "in")
        rows = json.loads(read(os.path.join(i, "ledger", "carry-second.json")))
        later_list = read(os.path.join(i, "lists", "later.sha256"))
        good = json.loads(read(os.path.join(i, "return", "findings.json")))[0]
        g = dict(good)
        g["found_in"] = {"form": "digest_list", "bundle_id": None, "sha256": hashlib.sha256(later_list).hexdigest(),
                         "files": len(later_list.decode("utf-8").splitlines()), "file_prefix": "after/"}
        unset = {k: v for k, v in rows[1].items() if k != "found_in"}
        carried = [rows[0], g, unset]                     # F-001 from S1, G-001 from S2, F-002 naming no set
        _write(os.path.join(i, "ledger", "across.json"), json.dumps(carried, indent=1) + "\n")
        digest = hashlib.sha256(read(os.path.join(i, "ledger", "across.json"))).hexdigest()

        def brief_of(name, sets):
            data = yaml.safe_load(read(os.path.join(i, "ledger", "brief.second.yml")).decode("utf-8"))
            data["earlier_findings"] = {"path": "across.json", "sha256": digest, "carry": ["F-001", "G-001", "F-002"],
                                        "strip_prefix": "after/"}
            data["finding_sets"] = sets
            path = os.path.join(i, "ledger", name)
            _write(path, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
            return path
        s1 = {"set_id": "S1", "form": "digest_list", "record": "../lists/earlier.sha256", "root": "../sets/earlier",
              "sha256": rows[0]["found_in"]["sha256"]}
        s2 = {"set_id": "S2", "form": "digest_list", "record": "../lists/later.sha256", "root": "../sets/later",
              "sha256": g["found_in"]["sha256"]}
        brief = brief_of("brief.across.yml", [s1, s2])
        bundles = (trv.SetSpec("bundle_record", os.path.join(i, "sets", "bundle.earlier.yml")),
                   trv.SetSpec("bundle_record", os.path.join(i, "sets", "bundle.later.yml")))
        b = trv.build(brief, bundles[0], bundles[1], os.path.join(w, "out"), os.path.join(w, "wh"), seed=trc.FIXTURE_SEED)
        expect(problems, b.stage == "ready", "the build across two sets stopped at %s: %s" % (b.stage, b.problems[:2]))
        if b.stage != "ready":
            return problems
        files = kit_files(os.path.join(w, "out"))
        expect(problems, files.get("carried/S1/notes/unit-01.qmd") == read(os.path.join(i, "sets", "earlier", "notes",
                                                                                        "unit-01.qmd"))
               and files.get("carried/S2/notes/unit-01.qmd") == read(os.path.join(i, "sets", "later", "notes",
                                                                                  "unit-01.qmd")),
               "the kit does not carry each quote's file as it stands in its own set")
        expect(problems, sorted(k for k in files if k.startswith("carried/")) == ["carried/S1/notes/unit-01.qmd",
                                                                                 "carried/S2/notes/unit-01.qmd"],
               "carried/ holds %s" % sorted(k for k in files if k.startswith("carried/")))
        pins = files["PINS.sha256"].decode("utf-8")
        expect(problems, " *carried/S1/notes/unit-01.qmd\n" in pins and " *carried/S2/notes/unit-01.qmd\n" in pins,
               "the carried files are not pinned")
        kit = yaml.safe_load(files["KIT.yml"].decode("utf-8"))
        expect(problems, [(s["set_id"], s["form"], s["sha256"], s["folder"], s["findings"]) for s in kit["finding_sets"]]
               == [("S1", "digest_list", s1["sha256"], "carried/S1", ["F-001"]),
                   ("S2", "digest_list", s2["sha256"], "carried/S2", ["G-001"])], "KIT.yml's finding_sets %s" %
               kit["finding_sets"])
        text = files["MISSION.md"].decode("utf-8")
        for needle in ("`F-001` was found in the set `S1`", "`carried/S1/notes/unit-01.qmd`, line 23, and in the later "
                       "set `after/notes/unit-01.qmd`", "`G-001` was found in the set `S2`",
                       "A finding with no `found_in` names a file of the earlier set once the prefix `after/` is removed",
                       "`earlier-findings.json` or `carried/`", "| `carried/` |"):
            expect(problems, needle in text, "the mission file does not say %r" % needle)
        expect(problems, "`F-002` was found" not in text, "F-002, which names no set, is given a set")
        plain_b, plain_out, _w = fixture_build(run, "carry-across-plain")
        ptext = read(os.path.join(plain_out, "kit", "MISSION.md")).decode("utf-8")
        pkit = yaml.safe_load(read(os.path.join(plain_out, "kit", "KIT.yml")).decode("utf-8"))
        expect(problems, pkit["finding_sets"] == [] and "carried/" not in ptext and (
            "the finding found wrong. A `file` value there names a file of the earlier set once the prefix `after/` is\n"
            "removed; in this kit that file is under `before/` when it differs or was removed, and under `after/` "
            "otherwise.") in ptext, "a brief of 0.1.0 no longer reads as before")
        # a finding set is read in full, as the two sets are: a file of it that does not match its digest is refused
        copy = os.path.join(w, "later-copy")
        shutil.copytree(os.path.join(i, "sets", "later"), copy)
        with open(os.path.join(copy, "notes", "unit-02.qmd"), "ab") as fh:
            fh.write(b"\nOne more line.\n")
        bad = brief_of("brief.across-bad.yml", [s1, dict(s2, root="../../later-copy")])
        b2 = trv.build(bad, bundles[0], bundles[1], os.path.join(w, "out2"), os.path.join(w, "wh2"), seed=trc.FIXTURE_SEED)
        expect(problems, b2.stage == "sets" and trv.codes_of(b2.problems) == ["SET_DIGEST_MISMATCH"]
               and "finding set S2" in b2.problems[0][1], "a finding set's file that does not match: %s %s" % (
                   b2.stage, b2.problems[:1]))
        copy2 = os.path.join(w, "later-copy2")
        shutil.copytree(os.path.join(i, "sets", "later"), copy2)
        moved = brief_of("brief.across-moved.yml", [s1, dict(s2, root="../../later-copy2")])
        b3 = trv.build(moved, bundles[0], bundles[1], os.path.join(copy2, "out3"), os.path.join(w, "wh3"),
                       seed=trc.FIXTURE_SEED)
        expect(problems, b3.stage == "places" and trv.codes_of(b3.problems) == ["KIT_OUTPUT_IN_SET"],
               "an output inside a finding set's root: %s %s" % (b3.stage, b3.problems[:2]))
        return problems
    run.case("TRV119", "the carry across sets (R5): a brief of 0.3.0 that carries F-001, found in one set, G-001, "
             "found in another, and F-002, which names no set, builds; each is checked against its own set (F-002 "
             "against the earlier set, as before); the kit carries each quote's file as it stands in its set, under "
             "carried/, pinned; KIT.yml lists each set with its findings; the mission file says where each came from "
             "and where its file stands; a kit of a 0.1.0 brief reads as before; a finding set is read in full", carry_across_sets)

    def ledger_knows_sets():
        problems = []
        w = ledger_world(run, "ledger-sets")
        rec = "in/ledger/decisions.md"
        steps = _steps_until(9) + [dict(trc.ledger_steps()[2], findings=["F-002"]),
                                    dict(trc.ledger_steps()[2], findings=["G-001"], said_on="2026-01-09"),
                                    {"cmd": "change", "findings": ["F-002", "G-001"], "changes": [rec],
                                     "date": "2026-01-09"},
                                    {"cmd": "carry", "write": "L-out/carry.json"}]
        for step in steps:
            probs, _r = trc.run_ledger_step(w, step)
            expect(problems, not probs, "%s: %s" % (step["cmd"], probs[:2]))
        revs, _p = trv.read_ledger(os.path.join(w, LEDGER_DIR))
        sets = {k: yaml.safe_load(read(os.path.join(w, k, "kit", "KIT.yml")).decode("utf-8"))["sets"]["later"]
                for k in ("k1", "k2")}
        for e in [e for e in revs[-1].entries if e["entry_kind"] == "finding"]:
            s = sets["k1" if e["review_id"].endswith("001") else "k2"]
            expect(problems, e["found_in"] == {"form": s["form"], "bundle_id": s["bundle_id"], "sha256": s["sha256"],
                                               "files": s["files"], "file_prefix": "after/"},
                   "%s: the ledger's found_in %s is not its kit's later set" % (e["finding_id"], e["found_in"]))
        rows = json.loads(read(os.path.join(w, "L-out", "carry.json")))
        expect(problems, [(r["finding_id"], r["found_in"]["form"], r["found_in"]["bundle_id"]) for r in rows] ==
               [("F-002", "digest_list", None), ("G-001", "bundle_record", "cdb-syn-1010-later")],
               "the carry's sets: %s" % [(r["finding_id"], r.get("found_in")) for r in rows])
        digest = hashlib.sha256(read(os.path.join(w, "L-out", "carry.json"))).hexdigest()
        data = yaml.safe_load(read(os.path.join(w, "in", "ledger", "brief.second.yml")).decode("utf-8"))
        data["earlier_findings"] = {"path": "../../L-out/carry.json", "sha256": digest, "carry": ["F-002", "G-001"],
                                    "strip_prefix": "after/"}
        data["finding_sets"] = [
            {"set_id": "S1", "form": "digest_list", "record": "../lists/earlier.sha256", "root": "../sets/earlier",
             "sha256": rows[0]["found_in"]["sha256"]},
            {"set_id": "S2", "form": "bundle_record", "record": "../sets/bundle.later.yml",
             "sha256": rows[1]["found_in"]["sha256"]}]
        brief = os.path.join(w, "in", "ledger", "brief.next.yml")
        _write(brief, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
        b = trv.build(brief, trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.earlier.yml")),
                      trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.later.yml")),
                      os.path.join(w, "next"), os.path.join(w, "next-wh"), seed=trc.FIXTURE_SEED)
        expect(problems, b.stage == "ready" and b.set_of == {"F-002": "S1", "G-001": "S2"},
               "a next brief that carries the carry, found in two sets, does not build: %s %s" % (b.stage, b.problems[:2]))
        return problems
    run.case("TRV120", "the ledger knows the set each finding was found in, taken from the kit its return was checked "
             "against (the first kit's later set for F-001 to F-005, the second kit's for G-001), and the carry writes "
             "it, so that a carry of findings found in two sets feeds a brief of 0.3.0 as it stands, and that brief "
             "builds (R5)", ledger_knows_sets)

    def ledger_of_0_2_0():
        problems = []
        w = run.world("ledger-0.2.0")
        folder = os.path.join(w, "L")
        shutil.copytree(os.path.join(FIX, "ledger-at-0.2.0", "L"), folder)
        found, summary = trv.check_ledger(folder)
        want = {"F-001": "resolved", "F-002": "changed", "F-003": "rejected", "F-004": "closed_without_recheck",
                "F-005": "changed", "G-001": "open"}
        expect(problems, not found and summary.get("dispositions") == want and summary.get("revisions") == 12,
               "the ledger of 0.2.0 does not check as at 0.2.0: %s %s" % (found[:2], summary.get("dispositions")))
        revs, _p = trv.read_ledger(folder)
        expect(problems, all(r.header["grammar_version"] == "0.2.0" for r in revs) and all(
            r.header["dispositions"] == trv.derive_dispositions(r.entries)[0] for r in revs),
               "a revision of 0.2.0 is not read with the dispositions 0.2.0 wrote")
        expect(problems, trv.render_decisions(revs[-1]).encode("utf-8") == read(os.path.join(
            FIX, "ledger-at-0.2.0", "out", "DECISIONS.md")), "the decision list differs from the one 0.2.0 wrote")
        probs, _r = trv.ledger_carry(folder, os.path.join(w, "carry.json"))
        expect(problems, not probs and read(os.path.join(w, "carry.json")) == read(os.path.join(
            FIX, "ledger-at-0.2.0", "out", "carry.json")), "the carry differs from the one 0.2.0 wrote: %s" % probs)
        before = revision_bytes(folder)
        rec = os.path.join(FIX, "ledger", "decisions.md")
        for label, (probs, _r) in (
                ("a recommendation", trv.ledger_recommend(folder, ["G-001"], "keep it", "2026-01-11", "v", "2026-01-11")),
                ("a change", trv.ledger_link_change(folder, ["G-001"], [rec], "2026-01-11", "v", "2026-01-11")),
                ("a decision", trv.ledger_human_answer(folder, ["G-001"], "leave unit 3 alone", trc.LEDGER_DECIDER,
                                                       "2026-01-11", rec, "item 2", "leave unit 3 as it is", None,
                                                       "item 2", "rejected", None, "v", "2026-01-11"))):
            expect(problems, trv.codes_of(probs) == ["LEDGER_GRAMMAR_OLD"], "%s on a ledger of 0.2.0: %s" % (label, probs))
        expect(problems, revision_bytes(folder) == before, "a command wrote a revision of a ledger of 0.2.0")
        # the revisions of one ledger are of one grammar: a 0.3.0 ledger whose second revision is written as 0.2.0
        mixed = os.path.join(w, "L-mixed")
        probs, _r = trv.ledger_start(mixed, "trl-syn-1010-mixed", "the made-up course", trc.LEDGER_DECIDER, "v",
                                     "2026-01-10")
        revs, _p = trv.read_ledger(mixed)
        added = {"entry_id": None, "entry_kind": "return_added", "made_by": {"role": "reviewer", "name": "R"},
                 "made_on": "2026-01-10", "recorded_by": "v", "recorded_on": "2026-01-10", "review_id": "R-001",
                 "review_revision": 1, "brief_id": "trb-x", "kit_pins_sha256": "0" * 64,
                 "return_manifest_sha256": "1" * 64, "pins_compared_with_build_report": True, "finding_ids": []}
        _write_revision(mixed, revs[-1], [added], grammar="0.2.0")
        found, _s = trv.check_ledger(mixed)
        expect(problems, trv.codes_of(found) == ["LEDGER_REVISION_INVALID"] and "of one grammar" in found[0][1],
               "a ledger of two grammars: %s" % found)
        return problems
    run.case("TRV121", "a ledger of 0.2.0, made by 0.2.0's own commands from the fixtures (ledger-at-0.2.0/), is read "
             "as 0.2.0 read it: it checks, every revision with the dispositions 0.2.0 wrote, and its decision list and "
             "carry are 0.2.0's own, byte for byte; no command of 0.3.0 writes a revision of it (LEDGER_GRAMMAR_OLD), "
             "and nothing is written; a ledger whose revisions are of two grammars is refused", ledger_of_0_2_0)
    own_find_cases(run)


SECOND_OWN = {"cmd": "own_find", "find": "in/ledger/own-find-2.json", "role": "orchestrating_session",
              "by": "the made-up orchestrating session", "on": "2026-01-09", "label": None, "place": "item 2"}


def own_find_cases(run):
    def entered():
        problems = []
        w = ledger_world(run, "own-find-entry")
        folder = os.path.join(w, LEDGER_DIR)
        for step in _steps_until(9):
            trc.run_ledger_step(w, step)
        probs, res = trc.run_ledger_step(w, {"cmd": "own_find"})
        expect(problems, not probs and res.get("finding_id") == "OWN-001", "the first find: %s %s" % (probs, res))
        buf = io.StringIO()
        rc = cli.main(["ledger-own-find", "--ledger", folder, "--find", os.path.join(w, "in", "ledger", "own-find-2.json"),
                       "--role", "orchestrating_session", "--found-by", "the made-up orchestrating session", "--found-on",
                       "2026-01-09", "--record", os.path.join(w, "in", "ledger", "own-finds.md"), "--place", "item 2",
                       "--set-bundle", os.path.join(w, "in", "sets", "bundle.later.yml"), "--set-sha256",
                       hashlib.sha256(read(os.path.join(w, "in", "sets", "bundle.later.yml"))).hexdigest(),
                       "--recorded-by", "the validator", "--recorded-on", "2026-01-10"], stream=buf)
        out_doc = json.loads(buf.getvalue())
        expect(problems, rc == 0 and out_doc["ledger"]["finding_id"] == "OWN-002" and all(ord(c) < 128 for c in
                                                                                         buf.getvalue()),
               "the second find, through the command line: %s" % buf.getvalue()[:300])
        revs, found = trv.read_ledger(folder)
        expect(problems, not found, "the ledger does not check: %s" % found[:2])
        own = [e for e in revs[-1].entries if e["entry_kind"] == "own_finding"]
        find = json.loads(read(os.path.join(FIX, "ledger", "own-find.json")))
        record = read(os.path.join(w, "in", "ledger", "own-finds.md"))
        later = read(os.path.join(w, "in", "sets", "bundle.later.yml"))
        e = own[0]
        expect(problems, len(own) == 2 and e["made_by"] == {"role": "change_writer",
                                                            "name": "the made-up writer of the change"}
               and e["made_on"] == "2026-01-07" and e["label"] == "W1" and own[1]["label"] is None
               and own[1]["made_by"]["role"] == "orchestrating_session" and e["decision_authority"] == "human_reserved",
               "who made each find, by role and name, and when: %s" % [(x["made_by"], x["made_on"]) for x in own])
        expect(problems, e["found"] == dict({"finding_id": "OWN-001"}, **find) and e["record"] == {
            "path": os.path.join(w, "in", "ledger", "own-finds.md"), "sha256": hashlib.sha256(record).hexdigest(),
            "place": "item 1"} and e["found_in"] == {"form": "bundle_record", "bundle_id": "cdb-syn-1010-later",
                                                     "sha256": hashlib.sha256(later).hexdigest(), "files": 6,
                                                     "file_prefix": ""},
               "the find's fields, its record or its set: %s %s" % (e["record"], e["found_in"]))
        forms = json.loads(read(os.path.join(w, "k2", "kit", "forms.json")))
        expect(problems, not re.match(forms["finding_id_pattern"], "OWN-001") and not re.match(
            forms["observation_id_pattern"], "OWN-001"), "a return could give the id OWN-001")
        trc.run_ledger_step(w, {"cmd": "decisions", "write": "L-out/DECISIONS.md"})
        text = read(os.path.join(w, "L-out", "DECISIONS.md")).decode("utf-8")
        expect(problems, "OWN-001, W1 (a find of the change's writer, not a reviewer's; open)" in text and
               "OWN-002 (a find of the orchestrating session, not a reviewer's; open)" in text and
               "- **Found by:** the change's writer, the made-up writer of the change, on 2026-01-07" in text and
               "- **The proposal (of the change's writer, not a reviewer's):**" in text,
               "the decision list does not mark the finds of the writer's own")
        own_block = re.split(r"^## \d+\. ", text, flags=re.M)
        expect(problems, not any(b.startswith("OWN-") and "The reviewer's proposal" in b for b in own_block),
               "an own find is given a reviewer's proposal")
        tail = text.split("Of them, finds of the change's writer or of the orchestrating session", 1)
        expect(problems, len(tail) == 2 and "| open | 2 |" in tail[1] and "| all | 2 |" in tail[1]
               and "| all | 8 |" in tail[0], "the counts do not give the finds of the writer's own apart")
        views = trv.finding_views(revs[-1].entries)
        expect(problems, views["OWN-001"]["disposition_reason"].startswith("entered as a find of the change's writer"),
               "the disposition reason of an own find: %s" % views["OWN-001"]["disposition_reason"])
        return problems
    run.case("TRV122", "a find of the writer's own (R6) is entered with who made it, by role and name, and when; an id "
             "OWN-001 on, in a form no return can give; its kind, place, file, line, quote, what is wrong, evidence and "
             "proposal in the forms of a return's finding; the set it was found in and the record that holds it, by "
             "path and digest; through the command line too; the decision list marks each as a find of the writer's "
             "or of the orchestrating session's, never a reviewer's, and its counts give them apart", entered)

    def like_any_other():
        problems = []
        w = ledger_world(run, "own-find-life")
        folder = os.path.join(w, LEDGER_DIR)
        rec = "in/ledger/own-finds.md"
        answer = {"cmd": "answer", "said_by": trc.LEDGER_DECIDER, "said_on": "2026-01-11", "record": rec,
                  "reading": None, "answered": "the bakery example says a rate per hour", "answered_place": "item 1"}
        steps = _steps_until(9) + [{"cmd": "own_find"}, dict(SECOND_OWN),
                                    {"cmd": "change", "findings": ["OWN-002"], "changes": [rec], "date": "2026-01-11"},
                                    dict(answer, findings=["OWN-001"], words="give each shift its hours",
                                         place="item 3", disposition="selected"),
                                    dict(answer, findings=["OWN-002"], words="leave the reading groups as they are",
                                         place="item 3", answered="the transfer example gives the books read",
                                         answered_place="item 2", disposition="rejected"),
                                    {"cmd": "change", "findings": ["OWN-001"], "changes": [rec], "date": "2026-01-12"},
                                    {"cmd": "recommend", "findings": ["OWN-001"], "text": "Recheck it in the next review.",
                                     "date": "2026-01-12"},
                                    {"cmd": "carry", "write": "L-out/carry-own.json", "findings": ["OWN-001"]}]
        dispositions = []
        for step in steps:
            probs, _r = trc.run_ledger_step(w, step)
            expect(problems, not probs, "%s: %s" % (step["cmd"], probs[:2]))
            if step["cmd"] not in ("carry",):
                revs, _p = trv.read_ledger(folder)
                d = revs[-1].header["dispositions"]
                dispositions.append((d.get("OWN-001"), d.get("OWN-002")))
        expect(problems, dispositions[9:] == [("open", None), ("open", "open"), ("open", "open"), ("selected", "open"),
                                              ("selected", "rejected"), ("changed", "rejected"), ("changed", "rejected")],
               "the own finds' dispositions, step by step: %s" % dispositions[9:])
        rows = json.loads(read(os.path.join(w, "L-out", "carry-own.json")))
        find = json.loads(read(os.path.join(FIX, "ledger", "own-find.json")))
        later = hashlib.sha256(read(os.path.join(w, "in", "sets", "bundle.later.yml"))).hexdigest()
        expect(problems, len(rows) == 1 and list(rows[0]) == list(trv.OWN_FOUND_KEYS) + ["found_by", "found_in"]
               and {k: rows[0][k] for k in find} == find and rows[0]["found_by"] == "change_writer"
               and rows[0]["found_in"]["sha256"] == later and rows[0]["found_in"]["file_prefix"] == "",
               "the carry of OWN-001: %s" % rows)
        # a next review carries it, from the set it was found in, and its recheck is taken and resolves it
        digest = hashlib.sha256(read(os.path.join(w, "L-out", "carry-own.json"))).hexdigest()
        data = yaml.safe_load(read(os.path.join(w, "in", "ledger", "brief.second.yml")).decode("utf-8"))
        data["review"] = {"review_id": "SYN-1010-TECH-REVIEW-003", "revision": 1}
        data["earlier_findings"] = {"path": "../../L-out/carry-own.json", "sha256": digest, "carry": ["OWN-001"],
                                    "strip_prefix": "after/"}
        data["finding_sets"] = [{"set_id": "S1", "form": "bundle_record", "record": "../sets/bundle.later.yml",
                                 "sha256": later}]
        brief = os.path.join(w, "in", "ledger", "brief.third.yml")
        _write(brief, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
        out, wh = os.path.join(w, "k3"), os.path.join(w, "k3-wh")
        b = trv.build(brief, trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.earlier.yml")),
                      trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.later.yml")), out, wh,
                      seed=trc.FIXTURE_SEED)
        expect(problems, b.stage == "ready" and "carried/S1/notes/unit-02.qmd" in b.kit
               and "a find of the change's writer, not a reviewer's" in b.kit["MISSION.md"].decode("utf-8"),
               "the next kit, which carries OWN-001: %s %s" % (b.stage, b.problems[:2]))
        if b.stage != "ready":
            return problems
        ret = os.path.join(out, "return")
        trc._copy_tree(os.path.join(FIX, "return"), ret, set())
        _write(os.path.join(ret, "corrections.json"), json.dumps([{
            "finding_id": "OWN-001", "judgment": "resolved", "new_problem": False, "other_places": [],
            "evidence": "Read the earlier find and the later text at the same place, mechanically, for the proof.",
            "finding_ids": []}], indent=1) + "\n")
        _remanifest(ret)
        probs, _s = trv.check_return(out, wh)
        expect(problems, not probs, "the next review's return does not check: %s" % probs[:2])
        probs, _r = trv.ledger_recheck(folder, out, wh, "2026-01-14", "the validator", "2026-01-14")
        expect(problems, not probs, "the recheck of OWN-001 from the kit that carried it is not taken: %s" % probs[:2])
        found, summary = trv.check_ledger(folder)
        expect(problems, not found and summary["dispositions"]["OWN-001"] == "resolved"
               and summary["dispositions"]["OWN-002"] == "rejected",
               "OWN-001 resolved by the recheck, OWN-002 closed on the decider's words: %s %s" % (
                   found[:1], summary.get("dispositions")))
        return problems
    run.case("TRV123", "a find of the writer's own is a finding like any other: a change linked to it while no "
             "decision is recorded closes nothing; the decider's words select a change or decide no change, which "
             "closes it; a recommendation decides nothing; the carry writes it with who found it and the set it was "
             "found in; a next brief of 0.3.0 that names that set carries it, and its kit marks it; that review's "
             "recheck is taken and resolves it (RS4's rule, R1 and R5 hold for it)", like_any_other)

    def changed_on_the_list():
        # R4 (mission CURR-TECHNICAL-REVIEW-V03-001): the review of mission 2's Part A left `changed` out of the
        # findings that wait (its M10), and every case passed, because no case made the list while a finding was
        # changed; this one makes it right after the change for F-001 and F-002 is linked
        problems = []
        w = ledger_world(run, "decisions-changed")
        for step in _steps_until(6):
            trc.run_ledger_step(w, step)
        probs, res = trc.run_ledger_step(w, {"cmd": "decisions", "write": "L-out/DECISIONS-changed.md"})
        text = read(os.path.join(w, "L-out", "DECISIONS-changed.md")).decode("utf-8")
        items = re.findall(r"^## (\d+)\. ([A-Z]-\d{3}) \(([^,]+), ([a-z_]+)\)", text, re.M)
        expect(problems, not probs and res.get("items") == ["F-001", "F-002", "F-005"] and items == [
            ("1", "F-001", "SYN-1010-TECH-REVIEW-001", "changed"), ("2", "F-002", "SYN-1010-TECH-REVIEW-001", "changed"),
            ("3", "F-005", "SYN-1010-TECH-REVIEW-001", "open")], "the items are %s (%s)" % (items, probs))
        blocks = re.split(r"^## \d+\. ", text, flags=re.M)[1:]
        expect(problems, len(blocks) == 3 and all(trv.QUESTION_CHANGED in b and "A change linked on 2026-01-06" in b
                                                  for b in blocks[:2]) and trv.QUESTION_OPEN in blocks[2]
               and trv.QUESTION_CHANGED not in blocks[2], "a changed finding's question or what has been done")
        tail = text.split("## Findings by disposition", 1)[-1]
        for d, n in (("changed", 2), ("open", 1), ("rejected", 1), ("closed_without_recheck", 1), ("all", 5)):
            expect(problems, "| %s | %d |" % (d, n) in tail, "the count of %s" % d)
        return problems
    run.case("TRV125", "the decision list for a ledger that holds a changed finding when the list is made: F-001 and "
             "F-002, changed and not rechecked, stand on it with the question whether to recheck or to close, beside "
             "F-005, which has no decision; the count gives two changed (R4, the review's M10)", changed_on_the_list)


# =====================================================================================================
# mission CURR-TECHNICAL-REVIEW-V03-001 (E3): the standing case against the line-ending class
# =====================================================================================================
RAW_COPIES = set()          # every repository file a case harness copied raw into a world, during this run
READ_COPIES = set()         # every repository file a world's copy was written of through the build's own reading
COPY_COUNT = {}
ROOT_ABS = os.path.abspath(ROOT)


def _note_copy(path, into):
    full = os.path.abspath(os.fspath(path))
    if os.path.normcase(full).startswith(os.path.normcase(ROOT_ABS) + os.sep):
        into.add(full[len(ROOT_ABS) + 1:].replace("\\", "/"))


def watch_copies():
    """For this run, note the source of every copy the two case harnesses make from the repository into a world. A
    raw copy: shutil.copyfile (the self-test's _copy_tree and its copy op call it), shutil.copy2 and shutil.copy, and
    shutil.copytree, whose every file under its source is noted (on Windows its copy function, copy2, copies through
    the system and not through copyfile, and copytree binds it when it is defined, so copytree is noted itself). A copy
    through the build's own reading: the self-test's put_template, which writes the template with its line endings
    made LF. Each copy is made as before; this notes its source and changes nothing else."""
    originals = {name: getattr(shutil, name) for name in ("copyfile", "copy2", "copy", "copytree")}
    put = trc.put_template

    def raw(name):
        def wrapper(src, dst, *args, **kwargs):
            if name == "copytree":
                for d, dirs, names in os.walk(src):
                    dirs[:] = [x for x in dirs if x != "_state"]
                    for n in names:
                        _note_copy(os.path.join(d, n), RAW_COPIES)
            else:
                _note_copy(src, RAW_COPIES)
            return originals[name](src, dst, *args, **kwargs)
        return wrapper
    for name in originals:
        setattr(shutil, name, raw(name))

    def put_template(source, target):
        _note_copy(source, READ_COPIES)
        return put(source, target)
    trc.put_template = put_template


def gitattributes_rules(text):
    """The rules of a .gitattributes file, in order: (pattern, {attribute: True | False | None | value}); `binary` is
    the macro -diff -merge -text, as Git defines it."""
    rules = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        state = {}
        for a in parts[1:]:
            if a == "binary":
                state.update(text=False, diff=False, merge=False)
            elif a.startswith("-"):
                state[a[1:]] = False
            elif a.startswith("!"):
                state[a[1:]] = None
            elif "=" in a:
                k, v = a.split("=", 1)
                state[k] = v
            else:
                state[a] = True
        rules.append((parts[0], state))
    return rules


def _glob_rx(pattern):
    """A pattern of .gitattributes as a regular expression: a pattern with a slash is matched against the whole path
    from the repository's top, one without against the file's name; `**/`, a final `/**`, `**`, `*` and `?` as Git
    reads them."""
    anchored = "/" in pattern.rstrip("/")
    p = pattern.lstrip("/")
    i, out = 0, ""
    while i < len(p):
        if p.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif p.startswith("/**", i) and i + 3 == len(p):
            out, i = out + "/.*", i + 3
        elif p.startswith("**", i):
            out, i = out + ".*", i + 2
        elif p[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif p[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(p[i]), i + 1
    return re.compile(out + r"\Z"), anchored


def attributes_of(rel, rules):
    """The attributes the rules give one path: every rule that matches it, in order, the later winning."""
    state = {}
    for pattern, attrs in rules:
        rx, anchored = _glob_rx(pattern)
        if rx.match(rel if anchored else rel.rsplit("/", 1)[-1]):
            state.update(attrs)
    return state


def line_endings_fixed(state):
    """True when a checkout cannot choose the file's line endings: it is not text (binary, -text), or it is text, or
    of text unspecified or auto, with eol=lf."""
    text, eol = state.get("text"), state.get("eol")
    return text is False or (text in (True, "auto", None) and eol == "lf")


def standing_cases(run):
    def line_endings_class():
        problems = []
        with open(os.path.join(ROOT, ".gitattributes"), "rb") as fh:
            rules = gitattributes_rules(fh.read().decode("utf-8"))
        listed = set()
        for name in trc.INPUTS:              # the self-test's own list of what it copies into every case world
            src = os.path.join(trc.FIXTURES, name)
            if os.path.isdir(src):
                for d, dirs, names in os.walk(src):
                    dirs[:] = [x for x in dirs if x != "_state"]
                    listed.update(os.path.relpath(os.path.join(d, n), ROOT).replace("\\", "/") for n in names)
            else:
                listed.add(os.path.relpath(src, ROOT).replace("\\", "/"))
        template = trv.MISSION_TEMPLATE_REL
        expect(problems, listed and listed <= RAW_COPIES,
               "the record of copies did not see the self-test copy its inputs (%d of %d not seen: %s)" % (
                   len(listed - RAW_COPIES), len(listed), sorted(listed - RAW_COPIES)[:5]))
        expect(problems, template in READ_COPIES and template not in RAW_COPIES,
               "the template is not copied through the build's own reading, or is copied raw")
        loose = sorted(r for r in RAW_COPIES | listed if not line_endings_fixed(attributes_of(r, rules)))
        expect(problems, not loose, "%d file(s) that a case harness copies raw into a case world have line endings a "
               "checkout decides, with no rule of .gitattributes that fixes them (eol=lf, or binary): %s" % (
                   len(loose), loose[:8]))
        COPY_COUNT.update(raw=len(RAW_COPIES), read=len(READ_COPIES), listed=len(listed))
        return problems
    run.case("TRV126", "the standing case against the line-ending class (E3): every file that the self-test's case "
             "harness or the validator copies from the repository into a case world, found from the self-test's own "
             "list of inputs and from every copy the two made during this run, has its line endings fixed by "
             ".gitattributes (eol=lf, or binary), or is copied through the build's own reading with its line endings "
             "made LF, as the template is", line_endings_class)


# =====================================================================================================
# no input ends in a traceback: a table of malformed inputs through the real commands (corrective V01-002)
# =====================================================================================================
BACKSLASH = chr(92)


def _remanifest(ret):
    names = sorted(n for n in os.listdir(ret) if n != "manifest.json" and os.path.isfile(os.path.join(ret, n)))
    rows = [{"name": n, "bytes": os.path.getsize(os.path.join(ret, n)),
             "sha256": hashlib.sha256(read(os.path.join(ret, n))).hexdigest()} for n in names]
    with open(os.path.join(ret, "manifest.json"), "wb") as fh:
        fh.write((json.dumps(rows, indent=1) + "\n").encode("utf-8"))


def _edit(path, old, new):
    """Replace the first `old` in a file (it must stand there), as the review's probes did."""
    data = read(path)
    old_b, new_b = (old.encode("utf-8"), new.encode("utf-8")) if isinstance(old, str) else (old, new)
    if old_b not in data:
        raise ValueError("the probe's text %r is not in %s" % (old, os.path.basename(path)))
    with open(path, "wb") as fh:
        fh.write(data.replace(old_b, new_b, 1))


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _json_edit(path, change):
    value = json.loads(read(path).decode("utf-8"))
    change(value)
    _write(path, json.dumps(value, indent=1) + "\n")


def _sub(path, pattern, repl):
    text = read(path).decode("utf-8")
    new, n = re.subn(pattern, lambda _m: repl, text, count=1)
    if n != 1:
        raise ValueError("the probe's pattern %r is not in %s" % (pattern, os.path.basename(path)))
    _write(path, new)


SECOND_PROTECTED = ("protected_content:\n- protection_id: P9\n  words: a second block that replaces the first\n"
                    "  said_by: C. Other\n  said_on: 2026-01-04\n  unchanged_files: []\n  protected_ideas:\n"
                    "  - an idea nobody asked to protect\n  not_protected: []\n  applies_to: nothing in particular\n")
ALIAS_BOMB = ("schema_type: technical_review_brief\nwithheld: [&a [x, x, x, x, x, x, x, x, x], "
              + ", ".join("&%s [%s]" % (b, ", ".join(["*" + a] * 9)) for a, b in zip("abcde", "bcdef")) + "]\n")
BRIEF_RAW = (
    ("an empty file", b"", "BRIEF_UNREADABLE"),
    ("a list at the top", b"- a\n- b\n", "BRIEF_UNREADABLE"),
    ("binary bytes", bytes(range(256)), "BRIEF_UNREADABLE"),
    ("tab indentation", b"schema_type: technical_review_brief\n\tgrammar_version: x\n", "BRIEF_UNREADABLE"),
    ("an unhashable key", b"schema_type: technical_review_brief\n? [a, b]\n: c\n", "BRIEF_UNREADABLE"),
    ("nested 5,000 deep", b"schema_type: technical_review_brief\nrequests: " + b"[" * 5000 + b"]" * 5000 + b"\n",
     "BRIEF_UNREADABLE"),
    ("an anchor that refers to itself", b"schema_type: technical_review_brief\nrequests: &a [*a]\n", "BRIEF_FIELD_MISSING"),
    ("a binary-tagged value", b"schema_type: technical_review_brief\nsubject: !!binary aGVsbG8=\n", "BRIEF_FIELD_MISSING"),
    ("a python-tagged value", b"schema_type: technical_review_brief\nsubject: !!python/object/apply:os.getcwd []\n",
     "BRIEF_UNREADABLE"),
    ("a set-tagged value", b"schema_type: technical_review_brief\nparts: !!set {edits: null}\n", "BRIEF_FIELD_MISSING"),
    ("nine aliases of nine aliases, six deep", ALIAS_BOMB.encode("utf-8"), "BRIEF_FIELD_MISSING"),
)
BRIEF_EDITS = (
    ("said_on with a time", "said_on: 2026-01-05", "said_on: 2026-01-05 10:00:00", "BRIEF_VALUE_INVALID"),
    ("words as a number", "words: no page names a weekday", "words: 12", "BRIEF_VALUE_INVALID"),
    ("carry as numbers", "  - F-001\n  - F-002\n", "  - 1\n  - 2\n", "BRIEF_VALUE_INVALID"),
    ("units as a mapping", "  units:\n  - unit-01\n  - unit-02\n", "  units:\n    a: 1\n", "BRIEF_VALUE_INVALID"),
    ("a NUL escape in the subject", "subject: The second review", 'subject: "' + BACKSLASH + "0 The second review",
     "BRIEF_UNREADABLE"),
    ("a findings path that is a folder", "path: earlier-return/findings.json", "path: earlier-return",
     "BRIEF_FINDINGS_FILE"),
    ("protected_content written twice", "course_facts:\n", SECOND_PROTECTED + "course_facts:\n", "BRIEF_UNREADABLE"),
    ("surface written twice", "surface: public\n", "surface: private\nsurface: public\n", "BRIEF_UNREADABLE"),
    ("a nested key written twice", "  said_by: A. Instructor\n  said_on: 2026-01-05\n",
     "  said_by: A. Instructor\n  said_by: B. Other\n  said_on: 2026-01-05\n", "BRIEF_UNREADABLE"),
    ("a lone surrogate escape in words", 'words: "Correct the two earlier findings in unit 1."',
     'words: "Correct the two earlier findings in unit 1.' + BACKSLASH + 'uD800"', "BRIEF_VALUE_INVALID"),
    ("an impossible date", "said_on: 2026-01-05", "said_on: 2026-13-45", "BRIEF_UNREADABLE"),
    ("a NUL escape in the findings path", "path: earlier-return/findings.json",
     'path: "earlier-return/findings.json' + BACKSLASH + '0"', "BRIEF_VALUE_INVALID"),
    ("two merge keys in one mapping", "review:\n  review_id: SYN-1010-TECH-REVIEW-002\n  revision: 1\n",
     "review: {<<: {review_id: SYN-1010-TECH-REVIEW-002}, <<: {revision: 1}}\n", "BRIEF_UNREADABLE"),
)


def _later_line(w, path_end):
    return next(ln for ln in read(os.path.join(w, "in", "lists", "later.sha256")).decode("utf-8").split("\n")
                if ln.endswith(path_end))


SET_PROBES = (
    # (label, form, the file under in/, the change, the code)
    ("bundle record: binary bytes", "bundle", "sets/bundle.later.yml", lambda w, d: bytes(range(256)),
     "SET_RECORD_INVALID"),
    ("bundle record: pages is a number", "bundle", "sets/bundle.later.yml",
     lambda w, d: d.replace(b"pages:", b"pages: 5\nold_pages:", 1), "SET_RECORD_INVALID"),
    ("bundle record: role_evidence is a list", "bundle", "sets/bundle.later.yml",
     lambda w, d: d.replace(b"role_evidence:", b"role_evidence: [1, 2]\n    old_role_evidence:", 1), "SET_RECORD_INVALID"),
    ("bundle record: one key twice", "bundle", "sets/bundle.later.yml", lambda w, d: d + b"\nbundle_root: sets/earlier\n",
     "SET_RECORD_INVALID"),
    ("bundle record: a surrogate escape in the bundle id", "bundle", "sets/bundle.later.yml",
     lambda w, d: d.replace(b"bundle_id: cdb-syn-1010-later\n",
                            ('bundle_id: "cdb-syn-1010-later' + BACKSLASH + 'ud800"\n').encode("ascii"), 1),
     "SET_RECORD_INVALID"),
    ("bundle record: two kit paths that differ only in case", "bundle", "sets/bundle.later.yml",
     lambda w, d: d.replace(b"  dest: notes/unit-02.qmd\n", b"  dest: Notes/Unit-01.qmd\n", 1), "SET_DUPLICATE_PATH"),
    ("bundle record: a kit path Windows keeps for a device", "bundle", "sets/bundle.later.yml",
     lambda w, d: d.replace(b"  dest: notes/unit-02.qmd\n", b"  dest: notes/aux.qmd\n", 1), "SET_PATH_ESCAPES"),
    ("digest list: binary bytes", "list", "lists/later.sha256", lambda w, d: bytes(range(256)), "SET_RECORD_INVALID"),
    ("digest list: a surrogate-like path", "list", "lists/later.sha256",
     lambda w, d: d + b"0" * 64 + b" *notes/\xed\xa0\x80.qmd\n", "SET_RECORD_INVALID"),
    ("digest list: a 5,000-character path", "list", "lists/later.sha256", lambda w, d: d + b"0" * 64 + b" *" + b"a" * 5000
     + b"\n", "SET_FILE_MISSING"),
    ("digest list: one file under two spellings", "list", "lists/later.sha256",
     lambda w, d: d + (_later_line(w, " *notes/unit-01.qmd").replace("notes/unit-01", "Notes/Unit-01") + "\n").encode(),
     "SET_DUPLICATE_PATH"),
    ("digest list: a name that ends in a dot", "list", "lists/later.sha256",
     lambda w, d: d + (_later_line(w, " *notes/unit-02.qmd") + ".\n").encode(), "SET_PATH_ESCAPES"),
    ("a page that is not UTF-8 (bundle, with items)", "bundle", "sets/later/notes/unit-01.qmd",
     lambda w, d: d + b"\xff\xfe", "SET_DIGEST_MISMATCH"),
)


def _ret_number_name(w, ret):
    _write(os.path.join(ret, "123"), "x")
    _remanifest(ret)
    _json_edit(os.path.join(ret, "manifest.json"), lambda rows: [r.update(name=123) for r in rows if r["name"] == "123"])


def _ret_repin(w, change):
    change(os.path.join(w, "o", "kit"))
    trc.apply_op(w, {"op": "repin", "path": "o/kit"})


def _ret_link(w, ret):
    target = os.path.join(w, "elsewhere")
    _write(os.path.join(target, "extra.txt"), "not pinned\n")
    trc._make_link(os.path.join(w, "o", "kit", "after", "linked"), target)


def _line_probe(value):
    return lambda w, ret: (_sub(os.path.join(ret, "findings.json"), r'"line": \d+', '"line": ' + value), _remanifest(ret))


# (label, the change to a built kit and the good return, the code, check-return's options)
RETURN_PROBES = (
    ("the manifest names a file by a number", _ret_number_name, "RET_VALUE", {}),
    ("findings is an object", lambda w, ret: (_write(os.path.join(ret, "findings.json"), '{"a": 1}'), _remanifest(ret)),
     "RET_MALFORMED", {}),
    ("findings rows hold lists as ids", lambda w, ret: (_write(os.path.join(ret, "findings.json"),
                                                               '[{"finding_id": ["G-001"]}]'), _remanifest(ret)),
     "RET_FIELDS", {}),
    ("findings.json is empty", lambda w, ret: (_write(os.path.join(ret, "findings.json"), ""), _remanifest(ret)),
     "RET_MALFORMED", {}),
    ("finding_ids is a string", lambda w, ret: (_sub(os.path.join(ret, "edit_checks.json"), r'"finding_ids": \[\s*\]',
                                                     '"finding_ids": "G-001"'), _remanifest(ret)), "RET_VALUE", {}),
    ("a NaN where a line is asked", _line_probe("NaN"), "RET_MALFORMED", {}),
    ("an Infinity where a line is asked", _line_probe("Infinity"), "RET_MALFORMED", {}),
    ("a number too large for a float where a line is asked", _line_probe("1e999"), "RET_MALFORMED", {}),
    ("a 400-digit line number", _line_probe("9" * 400), "RET_QUOTE_PLACE", {}),
    ("a 5,000-digit line number", _line_probe("9" * 5000), "RET_MALFORMED", {}),
    ("a line number written 12.0", _line_probe("12.0"), "RET_VALUE", {}),
    ("a line number written true", _line_probe("true"), "RET_VALUE", {}),
    ("priority written twice in a finding", lambda w, ret: (_edit(os.path.join(ret, "findings.json"), '"priority"',
                                                                  '"priority": "urgent",\n  "priority"'), _remanifest(ret)),
     "RET_MALFORMED", {}),
    ("a return file nested 100,000 deep", lambda w, ret: (_write(os.path.join(ret, "observations.json"),
                                                                 "[" * 100000 + "]" * 100000), _remanifest(ret)),
     "RET_MALFORMED", {}),
    ("recomputed as a number", lambda w, ret: (_json_edit(os.path.join(ret, "edit_checks.json"),
                                                          lambda rows: rows[0].update(recomputed=5)), _remanifest(ret)),
     "RET_VALUE", {}),
    ("a level row whose coding_id is a list", lambda w, ret: (_json_edit(os.path.join(ret, "levels.json"),
                                                                         lambda rows: rows[0].update(coding_id=["x"])),
                                                              _remanifest(ret)), "RET_VALUE", {}),
    ("a finding that names an edit whose check says no finding",
     lambda w, ret: (_json_edit(os.path.join(ret, "findings.json"), lambda rows: rows[0].update(edit_id="e001")),
                     _remanifest(ret)), "RET_LINK_EDIT", {}),
    ("the report is not UTF-8", lambda w, ret: (_write(os.path.join(ret, "TECHNICAL_REVIEW.md"),
                                                       read(os.path.join(ret, "TECHNICAL_REVIEW.md")) + b"\xff\xfe"),
                                                _remanifest(ret)), "RET_MALFORMED", {}),
    ("the return folder is missing", lambda w, ret: os.rename(ret, ret + "-moved"), "RET_FILE_MISSING", {}),
    ("a _state folder that holds a file in the kit", lambda w, ret: _write(
        os.path.join(w, "o", "kit", "after", "_state", "extra.txt"), "not pinned\n"), "RET_KIT_FILE_EXTRA", {}),
    ("a linked folder in the kit", _ret_link, "RET_KIT_LINK", {}),
    ("a linked folder in the kit, at check-pins", _ret_link, "RET_KIT_LINK", {"command": "check-pins"}),
    ("the build report is not JSON", lambda w, ret: _write(os.path.join(w, "w", "BUILD_REPORT.json"), "not json"),
     "RET_PINS_CHANGED", {}),
    ("the build report holds a key twice", lambda w, ret: _edit(os.path.join(w, "w", "BUILD_REPORT.json"),
                                                                '"pins_sha256"', '"pins_sha256": "x", "pins_sha256"'),
     "RET_PINS_CHANGED", {}),
    ("the coding key is not JSON", lambda w, ret: _write(os.path.join(w, "w", "coding_key.json"), "not json"),
     "RET_CODING_KEY", {}),
    ("the coding key is a list of numbers", lambda w, ret: _write(os.path.join(w, "w", "coding_key.json"), "[1, 2, 3]"),
     "RET_CODING_KEY", {}),
    ("the coding key holds a key twice", lambda w, ret: _edit(os.path.join(w, "w", "coding_key.json"), '"item_id"',
                                                              '"item_id": "x", "item_id"'), "RET_CODING_KEY", {}),
    ("forms.json changed and pinned again: a field without a name",
     lambda w, ret: _ret_repin(w, lambda kit: _json_edit(os.path.join(kit, "forms.json"),
                                                         lambda f: f["files"][0]["fields"][0].pop("name"))),
     "KIT_RECORD_INVALID", {"withheld": False}),
    ("forms.json pinned again with a key twice",
     lambda w, ret: _ret_repin(w, lambda kit: _edit(os.path.join(kit, "forms.json"), '"schema_type"',
                                                    '"schema_type": "x",\n "schema_type"')),
     "KIT_RECORD_INVALID", {"withheld": False}),
    ("KIT.yml pinned again with a key twice",
     lambda w, ret: _ret_repin(w, lambda kit: _write(os.path.join(kit, "KIT.yml"), read(os.path.join(kit, "KIT.yml"))
                                                     + b"schema_type: technical_review_kit\n")),
     "KIT_RECORD_INVALID", {"withheld": False}),
    ("KIT.yml pinned again as not YAML, at check-pins",
     lambda w, ret: _ret_repin(w, lambda kit: _write(os.path.join(kit, "KIT.yml"), "a: [\n")),
     "KIT_RECORD_INVALID", {"withheld": False, "command": "check-pins"}),
    ("edits.json pinned again as not JSON",
     lambda w, ret: _ret_repin(w, lambda kit: _write(os.path.join(kit, "edits.json"), "not json")),
     "KIT_RECORD_INVALID", {"withheld": False}),
)
GOOD_LIST = {"schema_type": trv.CODING_SCHEMA, "scale": ["understand", "apply"],
             "entries": [{"coding_id": "c1", "kind": "practice question", "unit": "unit-01", "text": "T"}]}
GOOD_LEVELS = [{"coding_id": "c1", "level": "apply", "reason": "r"}]
COMPARE_PROBES = (
    ("a scale that holds a list", dict(GOOD_LIST, scale=[["understand"], "apply"]),
     [{"coding_id": "c1", "level": ["understand"], "reason": "r"}], "CMP_INPUT_INVALID"),
    ("entries that are numbers", dict(GOOD_LIST, entries=[1, 2]), GOOD_LEVELS, "CMP_INPUT_INVALID"),
    ("an entry whose id is a list", dict(GOOD_LIST, entries=[{"coding_id": ["c1"], "text": "T"}]),
     [{"coding_id": ["c1"], "level": "apply", "reason": "r"}], "CMP_INPUT_INVALID"),
    ("a coding list nested 100,000 deep", "[" * 100000 + "]" * 100000, GOOD_LEVELS, "CMP_INPUT_INVALID"),
    ("an empty scale", dict(GOOD_LIST, scale=[]), GOOD_LEVELS, "CMP_LEVEL_UNKNOWN"),
    ("a coding list that holds a key twice", '{"schema_type": "x", ' + json.dumps(GOOD_LIST)[1:], GOOD_LEVELS,
     "CMP_INPUT_INVALID"),
    ("an entry whose unit is a list", dict(GOOD_LIST, entries=[dict(GOOD_LIST["entries"][0], unit=["unit-01"])]),
     GOOD_LEVELS, "CMP_INPUT_INVALID"),
    ("a level that is a list", GOOD_LIST, [{"coding_id": "c1", "level": ["apply"], "reason": "r"}], "CMP_LEVEL_UNKNOWN"),
    ("a NaN for a level", GOOD_LIST, '[{"coding_id": "c1", "level": NaN, "reason": "r"}]', "CMP_INPUT_INVALID"),
)


def _build_argv(w, brief="brief.yml", form="bundle", seed=trc.FIXTURE_SEED, withheld=None):
    i = os.path.join(w, "in")
    if form == "bundle":
        sets = ["--earlier-bundle", os.path.join(i, "sets", "bundle.earlier.yml"),
                "--later-bundle", os.path.join(i, "sets", "bundle.later.yml")]
    else:
        sets = ["--earlier-list", os.path.join(i, "lists", "earlier.sha256"), "--earlier-root", os.path.join(i, "sets", "earlier"),
                "--later-list", os.path.join(i, "lists", "later.sha256"), "--later-root", os.path.join(i, "sets", "later")]
    argv = ["build", "--brief", os.path.join(i, brief)] + sets + [
        "--out", os.path.join(w, "o"), "--withheld", withheld or os.path.join(w, "w")]
    return argv + (["--seed", seed] if seed else [])


def _run_command(main, argv):
    """(exit, codes, None) for one command run in-process, or (None, None, what went wrong)."""
    buf = io.StringIO()
    try:
        rc = main(argv, stream=buf)
    except (Exception, SystemExit) as exc:  # noqa: BLE001  (an escape of any kind is this case's failure)
        return None, None, "raised %s: %s" % (exc.__class__.__name__, trv.ascii_text(exc)[:200])
    text = buf.getvalue().rsplit("RESULT:", 1)[0]
    try:
        doc = json.loads(text)
    except ValueError:
        return None, None, "printed no JSON document"
    return rc, sorted({p["code"] for p in doc.get("problems", [])}), None


def malformed_cases(run):
    def table():
        problems, n_runs, n_modes = [], [0], [0]

        def world():
            w = run.world("malformed-%03d" % (n_runs[0] + 1))
            shutil.copytree(FIX, os.path.join(w, "in"))
            return w

        def judge(label, argv, want, mode_argv=None):
            n_runs[0] += 1
            rc, codes, wrong = _run_command(cli.main, argv)
            if wrong or rc != 1 or not codes or "TOOL_EXCEPTION" in codes or want not in codes:
                problems.append("%s (%s): %s" % (label, argv[0], wrong or "exit %s, codes %s, want %s" % (rc, codes, want)))
                return
            if mode_argv:
                n_modes[0] += 1
                rc2, codes2, wrong2 = _run_command(trc.main, mode_argv)
                if wrong2 or rc2 != 1 or codes2 != codes:
                    problems.append("%s (the check's %s): %s" % (label, mode_argv[0], wrong2 or "exit %s, codes %s, "
                                                                 "the command's %s" % (rc2, codes2, codes)))
        for label, raw, want in BRIEF_RAW:
            w = world()
            _write(os.path.join(w, "in", "brief.yml"), raw)
            judge(label, ["check-brief", "--brief", os.path.join(w, "in", "brief.yml")], want,
                  ["--brief", os.path.join(w, "in", "brief.yml")])
            judge(label, _build_argv(w), want)
        for label, old, new, want in BRIEF_EDITS:
            w = world()
            _edit(os.path.join(w, "in", "brief.yml"), old, new)
            judge(label, ["check-brief", "--brief", os.path.join(w, "in", "brief.yml")], want,
                  ["--brief", os.path.join(w, "in", "brief.yml")])
            judge(label, _build_argv(w), want)
        for label, form, rel, change, want in SET_PROBES:
            w = world()
            path = os.path.join(w, "in", *rel.split("/"))
            _write(path, change(w, read(path)))
            judge(label, _build_argv(w) if form == "bundle" else
                  _build_argv(w, brief="brief.edits-only.yml", form="list", seed=None), want)
        w = world()
        _write(os.path.join(w, "afile"), "a file, not a folder\n")
        judge("a withheld folder whose parent is a file", _build_argv(w, withheld=os.path.join(w, "afile", "wh")),
              "KIT_WRITE_FAILED")
        w = world()
        judge("a seed that holds a surrogate", _build_argv(w, seed="seed" + chr(0xD800)), "KIT_SEED")
        for label, change, want, opts in RETURN_PROBES:
            w = world()
            b = trv.build(os.path.join(w, "in", "brief.yml"),
                          trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.earlier.yml")),
                          trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.later.yml")),
                          os.path.join(w, "o"), os.path.join(w, "w"), seed=trc.FIXTURE_SEED)
            if b.stage != "ready":
                problems.append("%s: the base build stopped at %s" % (label, b.stage))
                continue
            ret = os.path.join(w, "o", "return")
            trc._copy_tree(os.path.join(FIX, "return"), ret, set())
            change(w, ret)
            command = opts.get("command", "check-return")
            tail = ["--withheld", os.path.join(w, "w")] if opts.get("withheld", True) else []
            judge(label, [command, "--out", os.path.join(w, "o")] + tail, want,
                  ["--return" if command == "check-return" else "--kit", os.path.join(w, "o")] + tail)
        for label, clist, levels, want in COMPARE_PROBES:
            w = run.world("malformed-%03d" % (n_runs[0] + 1))
            a, z = os.path.join(w, "list.json"), os.path.join(w, "levels.json")
            _write(a, clist if isinstance(clist, str) else json.dumps(clist))
            _write(z, levels if isinstance(levels, str) else json.dumps(levels))
            judge(label, ["compare-codings", "--first-levels", z, "--first-list", a, "--second-levels", z,
                          "--second-list", a, "--split-at", "apply"], want)
        if n_runs[0] < len(BRIEF_RAW) * 2 + len(BRIEF_EDITS) * 2 + len(SET_PROBES) + len(RETURN_PROBES) + 2 \
                + len(COMPARE_PROBES):
            problems.append("only %d of the table's runs ran" % n_runs[0])
        TABLE_COUNT.update(runs=n_runs[0], modes=n_modes[0])
        return problems
    run.case("TRV086", "a table of malformed inputs (the review's run_probes_3 and run_probes_3c inputs and more) "
             "through the real commands, and the check's path modes for the same inputs: each ends in exit 1 with a "
             "rule code of its own, never in an exception, another exit or TOOL_EXCEPTION", table)

    def long_paths():
        # review point R3 (mission CURR-TECHNICAL-REVIEW-V02-001), swept as a class: a path of 40,000 characters,
        # longer than Windows allows, at every place a command takes a path
        problems, n_runs = [], [0]
        w = run.world("long-paths")
        shutil.copytree(FIX, os.path.join(w, "in"))
        long_ = os.path.join(w, "a" * 40000)
        built = trv.build(os.path.join(w, "in", "brief.yml"),
                          trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.earlier.yml")),
                          trv.SetSpec("bundle_record", os.path.join(w, "in", "sets", "bundle.later.yml")),
                          os.path.join(w, "o"), os.path.join(w, "wh"), seed=trc.FIXTURE_SEED)
        expect(problems, built.stage == "ready", "the base build stopped at %s" % built.stage)
        trc._copy_tree(os.path.join(FIX, "return"), os.path.join(w, "o", "return"), set())
        long_brief = os.path.join(w, "in", "brief-long-findings.yml")
        _write(long_brief, read(os.path.join(w, "in", "brief.yml")).decode("utf-8").replace(
            "path: earlier-return/findings.json", "path: " + "b" * 40000))
        i = os.path.join(w, "in")
        bundles = ["--earlier-bundle", os.path.join(i, "sets", "bundle.earlier.yml"),
                   "--later-bundle", os.path.join(i, "sets", "bundle.later.yml")]
        tail = ["--seed", trc.FIXTURE_SEED]
        levels, clist = os.path.join(FIX, "return", "levels.json"), os.path.join(w, "o", "kit", "coding_items.json")
        rows = (
            ("the brief", cli.main, ["check-brief", "--brief", long_], "BRIEF_UNREADABLE"),
            ("the brief, at build", cli.main, ["build", "--brief", long_] + bundles + [
                "--out", os.path.join(w, "x1"), "--withheld", os.path.join(w, "x2")] + tail, "BRIEF_UNREADABLE"),
            ("the earlier findings file the brief names", cli.main, ["check-brief", "--brief", long_brief],
             "BRIEF_FINDINGS_FILE"),
            ("a bundle record", cli.main, ["build", "--brief", os.path.join(i, "brief.yml"), "--earlier-bundle", long_,
                                           "--later-bundle", os.path.join(i, "sets", "bundle.later.yml"), "--out",
                                           os.path.join(w, "x3"), "--withheld", os.path.join(w, "x4")] + tail,
             "SET_RECORD_INVALID"),
            ("a bundle record's input root", cli.main, ["build", "--brief", os.path.join(i, "brief.yml")] + bundles + [
                "--earlier-root", long_, "--out", os.path.join(w, "x5"), "--withheld", os.path.join(w, "x6")] + tail,
             "SET_ROOT_INVALID"),
            ("a digest list", cli.main, ["build", "--brief", os.path.join(i, "brief.edits-only.yml"), "--earlier-list",
                                         long_, "--earlier-root", os.path.join(i, "sets", "earlier"), "--later-list",
                                         os.path.join(i, "lists", "later.sha256"), "--later-root",
                                         os.path.join(i, "sets", "later"), "--out", os.path.join(w, "x7"),
                                         "--withheld", os.path.join(w, "x8")], "SET_RECORD_INVALID"),
            ("a digest list's root", cli.main, ["build", "--brief", os.path.join(i, "brief.edits-only.yml"),
                                                "--earlier-list", os.path.join(i, "lists", "earlier.sha256"),
                                                "--earlier-root", long_, "--later-list",
                                                os.path.join(i, "lists", "later.sha256"), "--later-root",
                                                os.path.join(i, "sets", "later"), "--out", os.path.join(w, "x9"),
                                                "--withheld", os.path.join(w, "x10")], "SET_ROOT_INVALID"),
            ("the output folder", cli.main, ["build", "--brief", os.path.join(i, "brief.yml")] + bundles + [
                "--out", long_, "--withheld", os.path.join(w, "x11")] + tail, "KIT_WRITE_FAILED"),
            ("the withheld folder", cli.main, ["build", "--brief", os.path.join(i, "brief.yml")] + bundles + [
                "--out", os.path.join(w, "x12"), "--withheld", long_] + tail, "KIT_WRITE_FAILED"),
            ("check-pins's output folder", cli.main, ["check-pins", "--out", long_], "RET_PINS_CHANGED"),
            ("check-pins's withheld folder", cli.main, ["check-pins", "--out", os.path.join(w, "o"), "--withheld", long_],
             "RET_PINS_CHANGED"),
            ("check-return's output folder", cli.main, ["check-return", "--out", long_], "RET_PINS_CHANGED"),
            ("check-return's withheld folder", cli.main, ["check-return", "--out", os.path.join(w, "o"), "--withheld",
                                                          long_], "RET_PINS_CHANGED"),
            ("a coding", cli.main, ["compare-codings", "--first-levels", long_, "--first-list", clist, "--second-levels",
                                    levels, "--second-list", clist, "--split-at", "apply"], "CMP_INPUT_INVALID"),
            ("a coding list", cli.main, ["compare-codings", "--first-levels", levels, "--first-list", clist,
                                         "--second-levels", levels, "--second-list", long_, "--split-at", "apply"],
             "CMP_INPUT_INVALID"),
            ("the check's brief mode", trc.main, ["--brief", long_], "BRIEF_UNREADABLE"),
            ("the check's kit mode", trc.main, ["--kit", long_], "RET_PINS_CHANGED"),
            ("the check's return mode", trc.main, ["--return", long_], "RET_PINS_CHANGED"),
        )
        for label, main, argv, want in rows:
            n_runs[0] += 1
            rc, codes, wrong = _run_command(main, argv)
            if wrong or rc != 1 or "TOOL_EXCEPTION" in (codes or []) or want not in (codes or []):
                problems.append("%s: %s" % (label, wrong or "exit %s, codes %s, want %s" % (rc, codes, want)))
        LONG_COUNT.update(runs=n_runs[0])
        return problems
    run.case("TRV087", "a path of 40,000 characters, longer than Windows allows, at every place a command or the "
             "check takes a path (a brief, its earlier findings file, a bundle record and its root, a digest list and "
             "its root, the output and withheld folders, the kit and return checks, both codings and coding lists): "
             "each ends in exit 1 with a rule code of its record's kind, never in TOOL_EXCEPTION (review point R3)",
             long_paths)

    def discard_link():
        problems = []
        target = os.path.join(run.world("discard-target"), "target")
        kept = os.path.join(target, "kept.txt")
        _write(kept, "the made-up target's own file\n")
        holder = str(scratch.new_scratch_dir("v3-trv-link-"))
        trc._make_link(os.path.join(holder, "linked-folder"), target)
        os.symlink(kept, os.path.join(holder, "linked-file"))
        gone = scratch.discard(holder)
        expect(problems, gone and not os.path.lexists(holder), "discard returned %s, and the world %s" % (
            gone, "is gone" if not os.path.lexists(holder) else "still stands"))
        expect(problems, os.path.isfile(kept) and read(kept) == b"the made-up target's own file\n",
               "discarding the world that held the links removed or changed their target")
        return problems
    run.case("TRV095", "discarding a world through scripts/_scratch.py removes the links in it, to a folder and to "
             "a file, and leaves the files of their made-up target, which stands in another world of this run",
             discard_link)


TABLE_COUNT = {}
LONG_COUNT = {}


# =====================================================================================================
# the registration
# =====================================================================================================
CONTRACTS = ("contracts/shared/technical_review_brief.yml", "contracts/shared/technical_review_kit.yml",
             "contracts/shared/technical_review_return.yml", "contracts/shared/technical_review_ledger.yml")


def registration_cases(run):
    def registration():
        problems = []
        import validate_v3_suite as suite  # noqa: PLC0415
        validators = {k: s for k, s, _w in suite.VALIDATORS}
        self_tests = {k: s for k, s, _w in suite.CHECK_SELF_TESTS}
        expect(problems, validators.get("technical_review") == "validate_v3_technical_review.py", "the suite's validator")
        expect(problems, self_tests.get("technical_review_records_check") == "check_technical_review_records.py",
               "the suite's check self-test")
        roster = set(validators) | set(self_tests) | {k for k, _s, _w in suite.INTEGRITY}

        def obliged(path):
            return {k for s, keys, _w in suite.GOVERNANCE_OBLIGATIONS
                    if path == s.rstrip("/") or path.startswith(s.rstrip("/") + "/") for k in keys}
        need = {"scripts/_technical_review.py": {"technical_review", "technical_review_records_check"},
                "scripts/technical_review_cli.py": {"technical_review"},
                "scripts/check_technical_review_records.py": {"technical_review", "technical_review_records_check"},
                "scripts/validate_v3_technical_review.py": {"technical_review"},
                "examples/technical_review_fixtures/cases/cases.yml": {"technical_review",
                                                                       "technical_review_records_check"},
                "scripts/_course_draft.py": {"technical_review", "technical_review_records_check"},
                "scripts/check_course_draft_bundle.py": {"technical_review", "technical_review_records_check"},
                "scripts/validate_v3_suite.py": {"technical_review"},
                "registries/available_foundation.v3.yml": {"technical_review"},
                "checks/shared/technical_review_records.yml": {"technical_review"},
                # the proof and the check's self-test allocate and discard their worlds through it (V01-002)
                "scripts/_scratch.py": {"technical_review", "technical_review_records_check"},
                # mission CURR-TECHNICAL-REVIEW-V02-001: every build reads the template
                "scripts/technical_review_mission_template.md": {"technical_review", "technical_review_records_check"}}
        for c in CONTRACTS:
            need[c] = {"technical_review"}
        for path, keys in need.items():
            expect(problems, keys <= obliged(path), "%s does not oblige %s" % (path, sorted(keys - obliged(path))))
        expect(problems, all(k in roster for _s, keys, _w in suite.GOVERNANCE_OBLIGATIONS for k in keys),
               "an obliged key is not rostered")
        with open(os.path.join(ROOT, "registries", "available_foundation.v3.yml"), "rb") as fh:
            reg = yaml.safe_load(fh.read().decode("utf-8"))
        contracts = {e["id"]: e for e in reg["contracts"]}
        checks = {e["id"]: e for e in reg["checks"]}
        for c in CONTRACTS:
            cid = "contract:" + os.path.basename(c)[:-4]
            expect(problems, contracts.get(cid, {}).get("canonical_path") == c, "%s is not indexed" % cid)
        chk = checks.get("check:technical_review_records", {})
        expect(problems, chk.get("canonical_path") == "checks/shared/technical_review_records.yml"
               and chk.get("executable") == "scripts/check_technical_review_records.py", "the check is not indexed")
        codes = {}
        for c in CONTRACTS + ("checks/shared/technical_review_records.yml",):
            with open(os.path.join(ROOT, *c.split("/")), "rb") as fh:
                rec = yaml.safe_load(fh.read().decode("utf-8"))
            expect(problems, rec.get("lifecycle") == "proposed" and rec.get("status") == "candidate",
                   "%s is not a proposed candidate" % c)
            codes.update(rec.get("rule_codes") or {})
        expect(problems, set(codes) == set(trv.CODES), "the records' rule codes differ from the module's: %s" %
               sorted(set(codes) ^ set(trv.CODES)))
        return problems
    run.case("TRV090", "the registration lines: the suite runs the validator and the self-test, every new surface "
             "and every direct dependency obliges them, the registry indexes the four contracts and the check, "
             "each record is a proposed candidate, and the records' rule codes are the module's", registration)


def main(argv=None):
    ap = argparse.ArgumentParser(description="validate_v3_technical_review (proposed candidate)")
    ap.add_argument("--keep-worlds", action="store_true", help="keep the run's worlds for inspection")
    a = ap.parse_args(argv)
    run = Run()
    watch_copies()          # for the standing case TRV126, which runs last (mission CURR-TECHNICAL-REVIEW-V03-001)
    print("validate_v3_technical_review: the technical review of a change, proposed candidate %s" % trv.TOOL_VERSION)
    print("  worlds under %s, %s at the end; the repository's tree is hashed before and after every case" % (
        trv.ascii_text(run.root), "kept" if a.keep_worlds else "discarded through scripts/_scratch.py"))
    committed(run)
    edits_cases(run)
    brief_items_cases(run)
    kit_cases(run)
    mission_cases(run)
    ledger_cases(run)
    malformed_cases(run)
    registration_cases(run)
    standing_cases(run)
    failed = [cid for cid, ok in RESULTS if not ok]
    if TABLE_COUNT:
        print("  note TRV086: %d runs of the commands, %d of them also through the check's path modes" % (
            TABLE_COUNT["runs"], TABLE_COUNT["modes"]))
    if LONG_COUNT:
        print("  note TRV087: %d places that take a path, each given one of 40,000 characters" % LONG_COUNT["runs"])
    if COPY_COUNT:
        print("  note TRV126: %d repository files copied raw into case worlds (the self-test's inputs %d of them), %d "
              "through the build's own reading" % (COPY_COUNT["raw"], COPY_COUNT["listed"], COPY_COUNT["read"]))
    print("  zero-write proof: %d cases, the tree of %d files hashed before and after each; %s" % (
        run.n, run.tree_files, "no byte moved" if not run.moved else "%d case(s) moved a byte" % run.moved))
    print("  %s" % trc.end_run(run.root, a.keep_worlds))
    print("CASES: %d, passed %d, failed %d" % (len(RESULTS), len(RESULTS) - len(failed), len(failed)))
    print("RESULT: %d ERROR" % len(failed))
    print("VERDICT: %s" % ("OK" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
