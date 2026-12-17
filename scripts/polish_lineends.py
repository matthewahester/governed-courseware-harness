#!/usr/bin/env python3
"""curriculum-agent-v3 — explicit line-ending & byte-identity model for Polish writes (proof-neutral).

The single source of truth for what each Polish hash MEANS. The Integral Transforms pilot surfaced a real
ambiguity: a working copy created through `shutil.copyfile` kept CRLF while the workbench's hashes assumed the
LF-normalized canonical text, so "expected postimage" and "physical bytes" silently disagreed. This module
makes the convention explicit and FAIL-CLOSED:

  * source_bytes_sha256      — the raw bytes of the external (course) source file, exactly as on disk;
  * source_line_endings      — lf | crlf | none  (mixed line endings or non-UTF-8 -> UNSUPPORTED, fail closed);
  * utf8_bom                 — whether the source carried a UTF-8 BOM;
  * canonical_text_sha256    — sha256 of the BOM-stripped, LF-normalized CANONICAL text (this is the bytes of the
                               governed _state working copy, and equals the declarative repair record's
                               preimage_sha256 / postimage_sha256);
  * output_line_ending_policy — how a future PROMOTE to the live source re-materializes bytes (default
                               preserve_source: re-apply the source's own endings + BOM). The governed _state
                               write is ALWAYS canonical LF regardless of the policy.
  * expected_output_bytes_sha256 — bytes a PROMOTE would produce for a given canonical postimage under the policy.

It reads and writes nothing on disk; it operates on bytes/str passed in. Ambiguous or unsupported representation
raises LineEndingError (the caller converts this to its own fail-closed error). No dependency beyond hashlib.
"""
import hashlib

BOM = b"\xef\xbb\xbf"
VALID_POLICIES = ("preserve_source", "canonical_lf")


class LineEndingError(Exception):
    """Raised when a text's line-ending / encoding representation is ambiguous or unsupported (fail closed)."""


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def has_bom(raw):
    return raw[:3] == BOM


def _decode(raw):
    """Decode UTF-8 (BOM-stripped). Non-UTF-8 is unsupported -> fail closed."""
    body = raw[3:] if has_bom(raw) else raw
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError as e:
        raise LineEndingError("source is not valid UTF-8 (unsupported representation): %s" % e)


def classify(raw):
    """Return 'lf' | 'crlf' | 'none' for a text's line-ending style. A file that mixes CRLF and bare LF, or
    that contains a bare CR, is AMBIGUOUS -> LineEndingError (fail closed). 'none' = a single line with no
    terminator. BOM is ignored for classification."""
    text = _decode(raw)
    crlf = text.count("\r\n")
    total_lf = text.count("\n")
    total_cr = text.count("\r")
    lone_lf = total_lf - crlf            # '\n' not part of a '\r\n'
    lone_cr = total_cr - crlf            # '\r' not part of a '\r\n' (a bare CR)
    if lone_cr > 0:
        raise LineEndingError("bare carriage return(s) present — ambiguous/unsupported line endings")
    if crlf > 0 and lone_lf > 0:
        raise LineEndingError("mixed CRLF and bare LF line endings — ambiguous/unsupported representation")
    if crlf > 0:
        return "crlf"
    if lone_lf > 0:
        return "lf"
    return "none"


def to_canonical_text(raw):
    """The canonical text: BOM stripped, uniform endings verified (raises on mixed), CRLF normalized to LF.
    This IS the byte content of the governed _state working copy."""
    style = classify(raw)                # raises on mixed / bare CR / non-UTF-8
    text = _decode(raw)
    if style == "crlf":
        text = text.replace("\r\n", "\n")
    return text


def is_canonical(raw):
    """True iff `raw` is already exactly its own canonical form (LF, no BOM, uniform). A CRLF or BOM-bearing
    working copy is NOT canonical — the guard that catches a copyfile-staged CRLF working copy."""
    try:
        return raw == to_canonical_text(raw).encode("utf-8")
    except LineEndingError:
        return False


def source_model(raw, output_line_ending_policy="preserve_source"):
    """The explicit byte-identity model for an external SOURCE file. Fail-closed on ambiguous representation.
    canonical_text_sha256 is the hash the workbench uses for preimage/postimage (the _state working copy)."""
    if output_line_ending_policy not in VALID_POLICIES:
        raise LineEndingError("unknown output_line_ending_policy %r" % output_line_ending_policy)
    canonical = to_canonical_text(raw)   # raises on ambiguous
    return {
        "source_bytes_sha256": sha256_bytes(raw),
        "source_line_endings": classify(raw),
        "utf8_bom": has_bom(raw),
        "canonical_text_sha256": sha256_bytes(canonical.encode("utf-8")),
        "output_line_ending_policy": output_line_ending_policy,
    }


def materialize(canonical_text, policy, source_line_endings, utf8_bom):
    """Produce the bytes a live PROMOTE would write for a canonical postimage under the policy. `preserve_source`
    re-applies the source's own endings (+ BOM); `canonical_lf` writes canonical LF (no BOM). Never used to write
    the _state sandbox (which is always canonical LF); it defines what a future live promotion would produce."""
    if policy not in VALID_POLICIES:
        raise LineEndingError("unknown output_line_ending_policy %r" % policy)
    text = canonical_text.replace("\r\n", "\n")    # canonical is LF; be defensive
    if policy == "preserve_source" and source_line_endings == "crlf":
        text = text.replace("\n", "\r\n")
    out = text.encode("utf-8")
    if policy == "preserve_source" and utf8_bom:
        out = BOM + out
    return out


def expected_output_bytes_sha256(canonical_text, policy, source_line_endings, utf8_bom):
    return sha256_bytes(materialize(canonical_text, policy, source_line_endings, utf8_bom))
