#!/usr/bin/env python3
"""check:fixture_line_endings — byte-exact fixtures must have an explicit LF policy.

WHY IT EXISTS. Commit 38098a4 contained byte-perfect blobs and still failed from a fresh Windows clone.
`core.autocrlf=true` rewrites unpinned text files to CRLF on checkout; four fixtures carry a RECORDED
SHA-256 taken over their LF bytes; the recorded hashes stopped matching and three tools failed against a
correct commit. The commit was right and the repository was still not portable, which is a defect a
content review cannot see — only an attribute policy can.

WHAT IS BYTE-EXACT, DERIVED NOT DECLARED. A tracked file is byte-exact when its RAW sha256 appears inside
another tracked file that does NOT normalize line endings before hashing. That is computed here by scanning
every tracked file for 64-hex tokens and matching them against the raw digest of every tracked file, so a
NEW byte-exact fixture added later is discovered rather than remembered. Nothing has to be kept in a list
that someone must remember to update.

TWO EXPLICIT PORTABLE POLICIES, NOT ONE. A byte-exact file is safe when git will materialize the same
bytes on every platform, and there are exactly two ways to promise that:

  * TEXT   — `text` set AND `eol=lf`. Git writes LF everywhere, so an LF-recorded hash keeps matching.
  * BINARY — `text` UNSET (`binary` / `-text`). Git performs no newline conversion in either direction,
             which is the strongest possible guarantee for a PNG, WebP, JPG or PDF.

Requiring `eol=lf` of a binary was this check's own defect: it contradicted the binary-safety doctrine
stated in its check record, and would have been "satisfied" only by marking an image as text — which is
precisely the corruption the `binary` pins exist to prevent. `text=unspecified` is NEITHER policy: it is
the absence of a decision, and it is the defect that shipped.

THE REGRESSIONS IT CATCHES:

  * NO POLICY        — a byte-exact file with no explicit text/binary decision at all. This is the defect
                       that shipped: correct bytes, no portability.
  * CRLF-DEPENDENT   — a byte-exact fixture pinned `eol=crlf`. The canonical representation is LF; pinning
                       one to CRLF would make the recorded hash a Windows-only fact and quietly re-break
                       every other checkout.
  * TEXT WITHOUT LF  — declared text but with no `eol`, so git still materializes native line endings and
                       the recorded hash is platform-dependent again.
  * AMBIGUOUS POLICY — attribute output this check cannot read as exactly one of the two policies,
                       including the contradictory `-text` plus an `eol` pin. An attribute pair nobody can
                       interpret is not a policy, and guessing at one is how the invariant would rot.
  * SILENT RAW REUSE — a consumer DECLARED newline-insensitive that has stopped normalizing. Those consumers
                       are why ~90 further files are not byte-exact; if one starts hashing raw bytes, its
                       sources become byte-exact with no policy and nothing else would notice. The claim is
                       therefore verified against the consumer's source, not trusted.

WHAT IT INSPECTS — THE COMMIT CANDIDATE, NOT ONLY HISTORY. The inventory is taken over
`git ls-files --cached --others --exclude-standard`: everything already committed or staged, plus every
nonignored untracked file. An earlier version enumerated `git ls-files` alone, so a byte-exact asset that
had not yet been added was invisible and the check passed — then failed the moment it was committed, with
no file changed in between. Staging must not be able to change this check's answer.

WHAT IT IS NOT. Not a line-ending framework. It governs exactly one invariant — that a recorded raw-byte
baseline stays reproducible across checkouts — and it takes no view on the line endings of anything else.
It also does not decide whether a check SHOULD be byte-exact: a check that compares normalized text is
correct and is deliberately left alone (page-observation A3 depends on that behaviour).

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:fixture_line_endings"

HEX64 = re.compile(rb"\b[0-9a-f]{64}\b")

# Consumers that NORMALIZE line endings before hashing, so the files they record are not byte-exact. Each
# entry names the path prefix it covers and the source that must still prove the normalization. The proof
# is re-run every time: a declaration nobody checks is how the invariant would rot.
NORMALIZING_CONSUMERS = (
    {"prefix": "handbook/",
     "normalizer": "handbook/tools/check_handbook_freshness.py",
     "evidence": rb'replace(b"\r\n", b"\n")',
     "why": ("the Handbook freshness tool digests every source line-ending-normalized, so its per-source "
             "SHA-256 baseline survives a CRLF checkout without pinning ~90 source files")},
)


def _run(args, cwd=None):
    # git writes paths as UTF-8 (or C-quoted ASCII under core.quotepath), never in the console's code page
    return subprocess.run(args, cwd=cwd or ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def inventory_files(root=None):
    """The repository CONTENT CANDIDATE: what a commit made now would contain.

    `--cached` is everything already committed or staged; `--others --exclude-standard` adds every
    nonignored untracked file and excludes generated/ignored state. Deduplicated, because a path can be
    reported by both halves.

    This is the fix for a real gap, not a preference. Enumerating `git ls-files` alone meant a byte-exact
    asset that was not yet added simply did not exist for this check: the suite ran clean, the files were
    committed unchanged, and the same check then failed — the input universe had changed, though no file
    had. A guard whose answer depends on whether you have run `git add` yet is not a guard.
    """
    base = root or ROOT
    out = _run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=base)
    seen, files = set(), []
    for f in out.split("\n"):
        f = f.strip()
        if f and f not in seen:
            seen.add(f)
            files.append(f)
    return files


# Retained name for any caller that still asks for the committed-only view; the check itself never uses
# it, because a committed-only view is exactly what let the gap through.
def tracked_files(root=None):
    out = _run(["git", "ls-files"], cwd=root or ROOT)
    return [f for f in out.split("\n") if f.strip()]


def byte_exact_paths(root=None):
    """{target: {files that record its RAW digest}} over the COMMIT CANDIDATE, minus normalizing consumers.

    This is the whole inventory, computed. A file earns its way in by having its raw bytes hashed somewhere
    that will compare that hash literally.
    """
    base = root or ROOT
    files = inventory_files(base)
    raw = {}
    for f in files:
        p = os.path.join(base, f.replace("/", os.sep))
        if os.path.isfile(p):
            try:
                raw.setdefault(hashlib.sha256(open(p, "rb").read()).hexdigest(), []).append(f)
            except OSError:
                pass
    prefixes = tuple(c["prefix"] for c in NORMALIZING_CONSUMERS)
    hits = {}
    for f in files:
        if f.startswith(prefixes):
            continue
        p = os.path.join(base, f.replace("/", os.sep))
        if not os.path.isfile(p):
            continue
        try:
            blob = open(p, "rb").read()
        except OSError:
            continue
        for m in set(HEX64.findall(blob)):
            for tgt in raw.get(m.decode(), []):
                if tgt != f:
                    hits.setdefault(tgt, set()).add(f)
    return hits


def eol_attr(path, root=None):
    """('set'|'unset'|'unspecified', 'lf'|'crlf'|'unspecified') for one path."""
    out = _run(["git", "check-attr", "text", "eol", "--", path], cwd=root or ROOT)
    vals = {}
    for line in out.strip().splitlines():
        parts = line.rsplit(": ", 2)
        if len(parts) == 3:
            vals[parts[1]] = parts[2]
    return vals.get("text", "unspecified"), vals.get("eol", "unspecified")


# The vocabulary `git check-attr` may report for these two attributes. Anything else is unreadable, and
# an attribute pair nobody can interpret is refused rather than guessed at.
TEXT_VALUES = ("set", "unset", "unspecified")
EOL_VALUES = ("lf", "crlf", "unspecified")


def policy_problems(root=None):
    """Every byte-exact file must carry ONE of the two explicit portable policies.

    TEXT is `text` set with `eol=lf`; BINARY is `text` unset, which is how git spells "never convert
    newlines in this file". `text=unspecified` is neither — it is the absence of a decision, and it is
    refused whatever the eol says, so binary recognition can never sweep up ordinary unpinned text.
    """
    errs = []
    for tgt, declarers in sorted(byte_exact_paths(root).items()):
        text, eol = eol_attr(tgt, root)
        who = ", ".join(sorted(declarers))[:120]
        if text not in TEXT_VALUES or eol not in EOL_VALUES:
            errs.append("AMBIGUOUS POLICY %s: `git check-attr` reported text=%r eol=%r, which is not a "
                        "policy this check can read. An attribute pair nobody can interpret is refused "
                        "rather than guessed at. Recorded in: %s" % (tgt, text, eol, who))
        elif text == "unset":
            # DECLARED BINARY (`binary` / `-text`): git performs no newline conversion in either
            # direction, so the recorded raw hash is reproducible on every platform. This is the
            # correct and only safe policy for a PNG, WebP, JPG or PDF — requiring `eol=lf` of one
            # would be satisfiable only by declaring an image to be text, which corrupts it.
            if eol != "unspecified":
                errs.append("AMBIGUOUS POLICY %s: it is declared BINARY (text unset) and also pinned "
                            "eol=%s. Those two say opposite things about whether git may rewrite its "
                            "newlines, so the file has no single policy. Drop the eol pin, or declare "
                            "it text. Recorded in: %s" % (tgt, eol, who))
        elif text == "set":
            if eol == "crlf":
                errs.append("CRLF-DEPENDENT %s: a byte-exact fixture is pinned `eol=crlf`. The canonical "
                            "representation is LF; pinning this to CRLF makes its recorded hash a "
                            "Windows-only fact and breaks every other checkout. Recorded in: %s"
                            % (tgt, who))
            elif eol != "lf":
                errs.append("TEXT WITHOUT LF %s: it is declared text but carries no `eol` pin, so git "
                            "still materializes native line endings and the recorded hash is a "
                            "per-platform fact. Add `eol=lf`. Recorded in: %s" % (tgt, who))
        else:
            errs.append("NO POLICY %s: its RAW sha256 is recorded in %s, but `git check-attr` reports "
                        "text=%s eol=%s — no explicit text or binary decision. On a core.autocrlf=true "
                        "checkout git rewrites a text file to CRLF and the recorded hash stops matching "
                        "— a correct commit that is not portable. Add `text eol=lf` for textual "
                        "material, or `binary` for an actual binary."
                        % (tgt, who, text, eol))
    return errs


def normalization_claims_problems(root=None):
    """Each DECLARED newline-insensitive consumer must still actually normalize."""
    base = root or ROOT
    errs = []
    for c in NORMALIZING_CONSUMERS:
        p = os.path.join(base, c["normalizer"].replace("/", os.sep))
        if not os.path.isfile(p):
            errs.append("SILENT RAW REUSE %s: the consumer declared newline-insensitive for %r is not on "
                        "disk, so the claim that its sources need no LF pin cannot be verified"
                        % (c["normalizer"], c["prefix"]))
            continue
        try:
            blob = open(p, "rb").read()
        except OSError as e:
            errs.append("%s could not be read (%s)" % (c["normalizer"], e))
            continue
        if c["evidence"] not in blob:
            errs.append("SILENT RAW REUSE %s: it is DECLARED newline-insensitive (%s), and every file under "
                        "%r is excluded from the byte-exact inventory on that basis — but it no longer "
                        "normalizes line endings before hashing. Those sources are now raw-byte-sensitive "
                        "with no LF policy, and nothing else would notice."
                        % (c["normalizer"], c["why"], c["prefix"]))
    return errs


def inventory_gap_problems():
    """Prove, in a THROWAWAY repository, that staging cannot change this check's answer.

    The gap being closed is not hypothetical: a byte-exact asset sat untracked while the suite ran
    clean, was committed unchanged, and the same check then failed. The input universe had moved; no
    file had. So the property under test is a same-answer property across the three states a file
    passes through — untracked, staged, committed — plus the guarantee that ignored scratch never
    enters the governed inventory at all.
    """
    import shutil
    import stat as _stat
    import tempfile

    probs = []
    tmp = tempfile.mkdtemp(prefix="fixture-eol-inventory-")

    def git(*args):
        subprocess.run(["git"] + list(args), cwd=tmp, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")

    def write(rel, data, mode="w"):
        p = os.path.join(tmp, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, mode + "b" if "b" not in mode else mode) as fh:
            fh.write(data if isinstance(data, bytes) else data.encode())

    try:
        git("init", "-q")
        git("config", "user.email", "regression@example.invalid")
        git("config", "user.name", "regression")
        git("config", "commit.gpgsign", "false")

        asset = b"one\ntwo\nthree\n"
        digest = hashlib.sha256(asset).hexdigest()
        write(".gitignore", "scratch/\n")
        write("assets/pinned.txt", asset, "wb")
        write("record.yml", "asset: assets/pinned.txt\nsha256: %s\n" % digest)
        # ignored scratch that WOULD be byte-exact if the inventory were naive about ignores
        write("scratch/copy.txt", asset, "wb")
        write("scratch/note.yml", "sha256: %s\n" % digest)

        def state():
            names = set(inventory_files(tmp))
            findings = policy_problems(tmp)
            return names, findings

        # --- with NO attribute policy, the asset must be reported in all three states ---------------
        write(".gitattributes", "# deliberately no policy for assets/pinned.txt\n")
        seen = {}
        names, findings = state()
        seen["untracked"] = [f for f in findings if "assets/pinned.txt" in f]
        if "assets/pinned.txt" not in names or "record.yml" not in names:
            probs.append("INVENTORY GAP: an untracked record and its untracked hash-pinned asset were "
                         "not inspected before commit — this is the defect the inventory change closes")
        if not seen["untracked"]:
            probs.append("INVENTORY GAP: an unpinned byte-exact asset was not reported while untracked")
        if any("scratch/" in f for f in names):
            probs.append("ignored scratch entered the governed inventory: %s"
                         % [f for f in names if "scratch/" in f][:2])

        git("add", "-A")
        _names, findings = state()
        seen["staged"] = [f for f in findings if "assets/pinned.txt" in f]

        git("commit", "-q", "-m", "regression fixture")
        _names, findings = state()
        seen["committed"] = [f for f in findings if "assets/pinned.txt" in f]

        kinds = {k: (v[0].split(" ", 2)[0] if v else "CLEAN") for k, v in seen.items()}
        if len(set(kinds.values())) != 1:
            probs.append("STAGING CHANGED THE ANSWER: the same unpinned asset was classified %r "
                         "across untracked/staged/committed; staging must not move this verdict"
                         % kinds)

        # --- and with a correct policy, all three states are clean ---------------------------------
        write(".gitattributes", "assets/*.txt text eol=lf\n")
        clean = {}
        clean["worktree"] = [f for f in policy_problems(tmp) if "assets/pinned.txt" in f]
        git("add", "-A")
        clean["staged"] = [f for f in policy_problems(tmp) if "assets/pinned.txt" in f]
        git("commit", "-q", "-m", "pin it")
        clean["committed"] = [f for f in policy_problems(tmp) if "assets/pinned.txt" in f]
        for where, found in clean.items():
            if found:
                probs.append("a correctly pinned byte-exact asset was reported at the %s state: %s"
                             % (where, found[0][:110]))
    except Exception as exc:  # noqa: BLE001
        probs.append("the inventory regression could not run (%s: %s)" % (type(exc).__name__, exc))
    finally:
        def _force(fn, path, _exc):
            os.chmod(path, _stat.S_IWRITE)
            fn(path)
        shutil.rmtree(tmp, onerror=_force)
    return probs


def self_test(root=None):
    """Prove each regression is caught, using synthetic attribute answers rather than real edits."""
    probs = []
    real_attr = globals()["eol_attr"]

    inventory = byte_exact_paths(root)
    if not inventory:
        probs.append("the byte-exact inventory is EMPTY, so this check would pass no matter what the "
                     "attributes said — the scan itself has stopped working")
    # (1) a byte-exact fixture with no policy is caught
    globals()["eol_attr"] = lambda p, r=None: ("unspecified", "unspecified")
    if not any("NO POLICY" in e for e in policy_problems(root)):
        probs.append("a byte-exact fixture with NO LF policy was accepted")
    # (2) a byte-exact fixture pinned CRLF is caught, and named as that distinct fault
    globals()["eol_attr"] = lambda p, r=None: ("set", "crlf")
    crlf = policy_problems(root)
    if not any("CRLF-DEPENDENT" in e for e in crlf):
        probs.append("a byte-exact fixture pinned `eol=crlf` was accepted")
    if any("NO POLICY" in e for e in crlf):
        probs.append("a CRLF-pinned fixture was reported as having no policy; the two faults are "
                     "different and must not be collapsed")
    # (3) LF-PINNED TEXT passes
    globals()["eol_attr"] = lambda p, r=None: ("set", "lf")
    if policy_problems(root):
        probs.append("correctly pinned LF text fixtures were reported as problems")
    # (4) EXPLICITLY BINARY passes — the policy git reports for `binary` / `-text`
    globals()["eol_attr"] = lambda p, r=None: ("unset", "unspecified")
    if policy_problems(root):
        probs.append("explicitly binary byte-exact content was reported as a problem; `-text` is how "
                     "git spells 'never convert this file', which is the strongest portability "
                     "guarantee there is")
    # (5) BINARY RECOGNITION MUST NOT LEAK. `unspecified` is the ABSENCE of a decision, not a binary
    #     declaration; if it were treated as safe, the original defect would pass silently.
    globals()["eol_attr"] = lambda p, r=None: ("unspecified", "unspecified")
    if not any("NO POLICY" in e for e in policy_problems(root)):
        probs.append("unspecified text was accepted as though it were declared binary")
    # (6) declared text with no eol pin still materializes native line endings
    globals()["eol_attr"] = lambda p, r=None: ("set", "unspecified")
    if not any("TEXT WITHOUT LF" in e for e in policy_problems(root)):
        probs.append("a byte-exact file declared text with no eol pin was accepted")
    # (7) contradictory and unreadable attribute pairs are refused, not guessed at
    globals()["eol_attr"] = lambda p, r=None: ("unset", "lf")
    if not any("AMBIGUOUS POLICY" in e for e in policy_problems(root)):
        probs.append("a file declared binary AND pinned eol=lf was accepted; the two contradict")
    globals()["eol_attr"] = lambda p, r=None: ("auto", "native")
    if not any("AMBIGUOUS POLICY" in e for e in policy_problems(root)):
        probs.append("attribute output this check cannot read was accepted")
    globals()["eol_attr"] = real_attr

    # (8) THE REAL COMMITTED BINARY ASSETS pass on their real attributes, with their bytes untouched.
    #     Named explicitly because they are the assets whose false failure this repair exists to end.
    base = root or ROOT
    binaries = [f for f in inventory_files(base)
                if f.startswith("template_profiles/identity_assets/")
                and f.rsplit(".", 1)[-1].lower() in ("png", "webp", "jpg")]
    if not binaries:
        probs.append("the identity image assets are not in the inventory, so their policy is untested")
    for f in binaries:
        text, eol = eol_attr(f, base)
        if (text, eol) != ("unset", "unspecified"):
            probs.append("%s reports text=%s eol=%s; a committed binary asset must be declared binary "
                         "and carry no eol pin" % (f, text, eol))
    real_errs = policy_problems(base)
    for f in binaries:
        if any(f in e for e in real_errs):
            probs.append("%s is a correctly declared binary and was still reported as a problem" % f)
    # (9) and REMOVING that binary declaration is a controlled failure rather than a silent pass
    globals()["eol_attr"] = (lambda p, r=None, _b=set(binaries), _real=real_attr:
                             ("unspecified", "unspecified") if p in _b else _real(p, r))
    stripped = policy_problems(base)
    for f in binaries:
        if not any("NO POLICY" in e and f in e for e in stripped):
            probs.append("stripping the binary attribute from %s did not produce a controlled failure"
                         % f)
    globals()["eol_attr"] = real_attr

    # (10) a declared-normalizing consumer that stopped normalizing is caught
    saved = globals()["NORMALIZING_CONSUMERS"]
    globals()["NORMALIZING_CONSUMERS"] = (
        dict(saved[0], evidence=b"this_normalization_no_longer_exists"),)
    if not any("SILENT RAW REUSE" in e for e in normalization_claims_problems(root)):
        probs.append("a consumer declared newline-insensitive that no longer normalizes was accepted")
    globals()["NORMALIZING_CONSUMERS"] = saved

    # (11) staging must not be able to change this check's answer
    probs.extend(inventory_gap_problems())

    # (12) git writes paths as UTF-8 (every name core.quotepath leaves unquoted), so its output is decoded as UTF-8
    #      whatever the console's code page and a non-ASCII path reaches the inventory intact
    #      (CURR-HARNESS-V1-AUDIT-FIX-001). git is answered as subprocess itself answers: the child's bytes decoded with
    #      the encoding asked for, else the locale's.
    import locale  # noqa: PLC0415
    import types  # noqa: PLC0415
    path_line = "examples/caf\u00e9\u2013fixture.yml\n"

    def git_answer(args, **kwargs):
        encoding = kwargs.get("encoding") or locale.getpreferredencoding(False)
        text = path_line.encode("utf-8").decode(encoding, kwargs.get("errors") or "strict")
        return types.SimpleNamespace(args=args, returncode=0, stdout=text, stderr="")

    saved_subprocess = globals()["subprocess"]
    globals()["subprocess"] = types.SimpleNamespace(run=git_answer, PIPE=saved_subprocess.PIPE)
    try:
        decoded = _run(["git", "ls-files"])
    except Exception as exc:  # noqa: BLE001
        decoded = "%s: %s" % (type(exc).__name__, exc)
    finally:
        globals()["subprocess"] = saved_subprocess
    if decoded != path_line:
        probs.append("git's UTF-8 output was not decoded as UTF-8: %r, not %r" % (decoded, path_line))

    # the REAL repository must satisfy both halves
    probs.extend(policy_problems(root))
    probs.extend(normalization_claims_problems(root))
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--list", action="store_true", help="print the derived byte-exact inventory")
    a = ap.parse_args(argv)
    print(CHECK_ID)
    if a.list:
        for tgt, who in sorted(byte_exact_paths().items()):
            text, eol = eol_attr(tgt)
            print("  %-64s text=%-11s eol=%-11s (recorded in %d file(s))"
                  % (tgt, text, eol, len(who)))
    errs = self_test() if a.self_test else (policy_problems() + normalization_claims_problems())
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
