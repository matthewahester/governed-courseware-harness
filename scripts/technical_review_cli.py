#!/usr/bin/env python3
"""technical_review_cli: the commands of the technical review of a change (PROPOSED candidate, version 0.3.0).

Commands (docs/technical-review-model.md):
  check-brief      check one brief (contract:technical_review_brief) and the findings file it names
  build            build the kit from a brief and two sets; `--check` prints the build report and writes nothing
  check-pins       check that a kit still matches its pins (and the build report's digest of them)
  check-return     check a reviewer's return against its kit; reads only
  compare-codings  compare two codings of the same texts, each with its coding list

The findings ledger of one offering's revision (mission CURR-TECHNICAL-REVIEW-V02-001), a folder of revisions r1,
r2 and so on, each of which holds every entry of the one before it byte for byte and adds:
  ledger-start            start a ledger in a new folder (revision r1)
  ledger-add-return       add the findings of a return that check-return passes against its kit
  ledger-human-answer     record a decision of the human: his words verbatim, the message they answered, the
                          date, the record that holds them, and the disposition they decide
  ledger-link-change      link the change set or bundle record that carries a change, by path and digest
  ledger-recheck          record a later review's recheck from that review's checked corrections.json
  ledger-recommend        record a recommendation of the orchestrating session for the decision list
  ledger-own-find         enter a find of the change set's writer or of the orchestrating session, marked as such,
                          its place checked against the set it names and its words against the record that holds it
  ledger-check            check every revision of the ledger, and compute each finding's disposition again
  ledger-decisions        write the list of decisions that wait on the human, from the last revision
  ledger-carry            write, for a next brief, the earlier findings changed and not yet rechecked (or those of
                          them that --findings names), each with the set it was found in

Each set is a Course Draft bundle record (`--earlier-bundle RECORD`, with `--earlier-root` the record's input root,
by default the record's own folder) or a digest list (`--earlier-list LIST --earlier-root FOLDER`); the same for
the later set. A build writes only into `--out` and `--withheld`, two folders that must not exist, outside this
repository, outside both sets' roots and outside any `_state`, and not one inside the other.

Output is one JSON document, ASCII only, so it reads the same on every console. Exit 0: clean. Exit 1: a refusal
or a problem, each with its rule code. Exit 2: the command line itself is wrong. Nothing is sent anywhere; no
model, network, subprocess or clock is used.

check-pins and check-return print `covered`: whether the pins file was compared with the build report (true only
when --withheld was given and the comparison ran) and whether the coding summary was made. The last line of every
command: an exception nobody foresaw is printed as one JSON document under TOOL_EXCEPTION, with its type and
message, and exit 1 (corrective CURR-TECHNICAL-REVIEW-V01-002).
"""
import argparse
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _technical_review as trv  # noqa: E402


def _emit(stream, payload):
    stream.write(json.dumps(payload, indent=1, ensure_ascii=True) + "\n")


def _result(problems, **extra):
    out = {"verdict": "OK" if not problems else "PROBLEMS",
           "problems": [{"code": c, "message": trv.ascii_text(m)} for c, m in problems]}
    out.update(extra)
    return out


def _set_spec(p, a, which):
    """The set a command line names; a wrong combination is a wrong command line (exit 2, by argparse)."""
    bundle, listing, root = (getattr(a, "%s_bundle" % which), getattr(a, "%s_list" % which),
                             getattr(a, "%s_root" % which))
    if bool(bundle) == bool(listing):
        p.error("give exactly one of --%s-bundle and --%s-list" % (which, which))
    if bundle:
        return trv.SetSpec("bundle_record", bundle, root)
    if not root:
        p.error("--%s-list needs --%s-root" % (which, which))
    return trv.SetSpec("digest_list", listing, root)


def parser():
    p = argparse.ArgumentParser(prog="technical_review_cli.py",
                                description="The technical review of a change: model-free core (proposed candidate).")
    sub = p.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check-brief", help="check one brief")
    c.add_argument("--brief", required=True)
    b = sub.add_parser("build", help="build the kit")
    b.add_argument("--brief", required=True)
    for which in ("earlier", "later"):
        b.add_argument("--%s-bundle" % which, default=None, help="the %s set's bundle record" % which)
        b.add_argument("--%s-list" % which, default=None, help="the %s set's digest list" % which)
        b.add_argument("--%s-root" % which, default=None,
                       help="the input root of the bundle record, or the folder the digest list's paths are under")
    b.add_argument("--out", required=True, help="the output folder (must not exist)")
    b.add_argument("--withheld", required=True, help="the withheld folder (must not exist)")
    b.add_argument("--seed", default=None, help="the seed of the coding ids; needed exactly when a coding is asked for")
    b.add_argument("--check", action="store_true", help="print the build report and write nothing")
    k = sub.add_parser("check-pins", help="check a kit against its pins")
    k.add_argument("--out", required=True)
    k.add_argument("--withheld", default=None)
    r = sub.add_parser("check-return", help="check a return against its kit")
    r.add_argument("--out", required=True)
    r.add_argument("--withheld", default=None)
    m = sub.add_parser("compare-codings", help="compare two codings of the same texts")
    for which in ("first", "second"):
        m.add_argument("--%s-levels" % which, required=True, help="the %s coding (a levels.json)" % which)
        m.add_argument("--%s-list" % which, required=True, help="the %s coding's list (a coding_items.json)" % which)
    m.add_argument("--split-at", required=True, help="the level at which the scale is split into two groups")

    def ledger_command(name, help_text, recorded=True):
        s = sub.add_parser(name, help=help_text)
        s.add_argument("--ledger", required=True, help="the ledger's folder")
        if recorded:
            s.add_argument("--recorded-by", required=True, help="who runs this command (the orchestrating session)")
            s.add_argument("--recorded-on", required=True, help="when, beginning with a date YYYY-MM-DD")
        return s
    s = ledger_command("ledger-start", "start a ledger in a new folder")
    s.add_argument("--ledger-id", required=True, help="trl-<slug>")
    s.add_argument("--subject", required=True, help="the offering's revision the ledger is for")
    s.add_argument("--decider", required=True, help="the human whose recorded words alone decide")
    for name, what in (("ledger-add-return", "add the findings of a checked return"),
                       ("ledger-recheck", "record a later review's recheck from its checked return")):
        s = ledger_command(name, what)
        s.add_argument("--out", required=True, help="the review's output folder (kit/ and return/)")
        s.add_argument("--withheld", default=None, help="the review's withheld folder")
        s.add_argument("--returned-on", required=True, help="when the return came back")
    s = ledger_command("ledger-human-answer", "record a decision of the human")
    s.add_argument("--findings", required=True, help="the finding ids, separated by commas")
    s.add_argument("--words", required=True, help="his words, verbatim")
    s.add_argument("--said-by", required=True)
    s.add_argument("--said-on", required=True, help="when, beginning with a date YYYY-MM-DD")
    s.add_argument("--record", required=True, help="the record that holds his words")
    s.add_argument("--place", required=True, help="where in that record")
    s.add_argument("--answered", required=True, help="the message his words answered, quoted verbatim")
    s.add_argument("--answered-record", default=None, help="the record that holds that message (default: --record)")
    s.add_argument("--answered-place", required=True)
    s.add_argument("--disposition", required=True, help="selected | rejected | closed_without_recheck")
    s.add_argument("--reading", default=None, help="the orchestrating session's reading of his words, if any")
    s = ledger_command("ledger-link-change", "link a change")
    s.add_argument("--findings", required=True)
    s.add_argument("--change", action="append", required=True, help="a change set's record or a bundle record")
    s.add_argument("--changed-on", required=True)
    s = ledger_command("ledger-recommend", "record a recommendation of the orchestrating session")
    s.add_argument("--findings", required=True)
    s.add_argument("--recommendation", required=True)
    s.add_argument("--made-on", required=True)
    s = ledger_command("ledger-own-find", "enter a find of the change set's writer or of the orchestrating session")
    s.add_argument("--find", required=True, help="a JSON file of one object: unit, place, file, line, quote, kind, "
                   "what_is_wrong, evidence, proposed_action, in the forms of a return's finding; the file is a path "
                   "of the set named below")
    s.add_argument("--role", required=True, help="change_writer | orchestrating_session")
    s.add_argument("--found-by", required=True, help="who made the find, by name")
    s.add_argument("--found-on", required=True, help="when, beginning with a date YYYY-MM-DD")
    s.add_argument("--label", default=None, help="the name the record gives the find, if any")
    s.add_argument("--record", required=True, help="the record that holds the find; its what_is_wrong stands there")
    s.add_argument("--place", required=True, help="where in that record")
    s.add_argument("--set-bundle", default=None, help="the set the find was found in: a bundle record")
    s.add_argument("--set-list", default=None, help="or a digest list")
    s.add_argument("--set-root", default=None, help="the bundle record's input root, or the digest list's root")
    s.add_argument("--set-sha256", required=True, help="the digest of the set's record or list")
    ledger_command("ledger-check", "check the ledger", recorded=False)
    for name, what in (("ledger-decisions", "write the decision list"),
                       ("ledger-carry", "write the earlier findings for a next brief")):
        s = ledger_command(name, what, recorded=False)
        s.add_argument("--write", required=True, help="the new file to write")
        if name == "ledger-carry":
            s.add_argument("--findings", default=None, help="the findings to carry, separated by commas, each waiting "
                           "for a recheck (default: every finding that waits for one)")
    return p


def _ids(text):
    return [x.strip() for x in text.split(",") if x.strip()]


def _ledger(a):
    """(problems, extra) for one ledger command."""
    c = a.command
    if c == "ledger-start":
        return trv.ledger_start(a.ledger, a.ledger_id, a.subject, a.decider, a.recorded_by, a.recorded_on)
    if c == "ledger-add-return":
        return trv.ledger_add_return(a.ledger, a.out, a.withheld, a.returned_on, a.recorded_by, a.recorded_on)
    if c == "ledger-recheck":
        return trv.ledger_recheck(a.ledger, a.out, a.withheld, a.returned_on, a.recorded_by, a.recorded_on)
    if c == "ledger-human-answer":
        return trv.ledger_human_answer(a.ledger, _ids(a.findings), a.words, a.said_by, a.said_on, a.record, a.place,
                                       a.answered, a.answered_record, a.answered_place, a.disposition, a.reading,
                                       a.recorded_by, a.recorded_on)
    if c == "ledger-link-change":
        return trv.ledger_link_change(a.ledger, _ids(a.findings), a.change, a.changed_on, a.recorded_by,
                                      a.recorded_on)
    if c == "ledger-recommend":
        return trv.ledger_recommend(a.ledger, _ids(a.findings), a.recommendation, a.made_on, a.recorded_by,
                                    a.recorded_on)
    if c == "ledger-own-find":
        return trv.ledger_own_find(a.ledger, a.find, a.role, a.found_by, a.found_on, a.label, a.record, a.place,
                                   a.own_set, a.set_sha256, a.recorded_by, a.recorded_on)
    if c == "ledger-check":
        return trv.check_ledger(a.ledger)
    if c == "ledger-decisions":
        return trv.ledger_decisions(a.ledger, a.write)
    return trv.ledger_carry(a.ledger, a.write, _ids(a.findings) if a.findings is not None else None)


def _command(p, a, stream):
    if a.command == "check-brief":
        _brief, problems = trv.check_brief_file(a.brief)
        _emit(stream, _result(problems, command="check-brief"))
        return 1 if problems else 0
    if a.command == "build":
        earlier, later = _set_spec(p, a, "earlier"), _set_spec(p, a, "later")
        b = trv.build(a.brief, earlier, later, a.out, a.withheld, seed=a.seed, check_only=a.check)
        if b.stage != "ready":
            _emit(stream, _result(b.problems, command="build", stopped_at=b.stage,
                                  wrote="incomplete" if b.stage == "write" else False))
            return 1
        _emit(stream, _result([], command="build", wrote=not a.check, report=b.report))
        return 0
    if a.command == "check-pins":
        covered = {}
        problems, _files = trv.check_kit(a.out, a.withheld, covered)
        _emit(stream, _result(problems, command="check-pins", covered=covered))
        return 1 if problems else 0
    if a.command == "check-return":
        covered = {}
        problems, summary = trv.check_return(a.out, a.withheld, covered)
        _emit(stream, _result(problems, command="check-return", covered=covered, summary=summary))
        return 1 if problems else 0
    if a.command.startswith("ledger-"):
        if a.command == "ledger-own-find":
            if bool(a.set_bundle) == bool(a.set_list):
                p.error("give exactly one of --set-bundle and --set-list")
            if a.set_list and not a.set_root:
                p.error("--set-list needs --set-root")
            a.own_set = (trv.SetSpec("bundle_record", a.set_bundle, a.set_root) if a.set_bundle else
                         trv.SetSpec("digest_list", a.set_list, a.set_root))
        problems, extra = _ledger(a)
        _emit(stream, _result(problems, command=a.command, ledger=extra))
        return 1 if problems else 0
    problems, report = trv.compare_codings(a.first_levels, a.first_list, a.second_levels, a.second_list, a.split_at)
    _emit(stream, _result(problems, command="compare-codings", comparison=report))
    return 1 if problems else 0


def main(argv=None, stream=None):
    stream = stream or sys.stdout
    p = parser()
    a = p.parse_args(argv)
    try:
        return _command(p, a, stream)
    except Exception as exc:  # noqa: BLE001  (the last line: an exception nobody foresaw ends in a rule code)
        _emit(stream, _result([trv.unforeseen(exc)], command=a.command,
                              exception={"type": exc.__class__.__name__, "message": trv.ascii_text(str(exc))[:2000]}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
