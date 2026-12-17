#!/usr/bin/env python3
"""curriculum-agent-v3 — the Courseware Context Gateway TRANSPORT (candidate, v0.1).

ONE REQUEST PER PROCESS. One strict JSON object on stdin; exactly one strict JSON object on stdout;
diagnostics on stderr only. No daemon, no socket, no HTTP listener, no shell, no interactive prompt,
and no resident state of any kind between invocations.

NOTHING IS CONVEYED BY ARGUMENT. This command takes NO command-line arguments at all - no root, no
path, no artifact id, no question, no credential, no flag. Anything on the command line is refused
before stdin is read. A command line is broadly readable while the process runs (a process listing
exposes it to other users on the machine) and is commonly retained in shell history; a request body
read from stdin is neither. That is a narrower and checkable claim than "cannot be captured": stdin
content still lives in this process's memory and could appear in a crash dump, a core file, or a
debugger, exactly as any other in-memory data would. The argument surface is closed because it is one
avenue that can be closed completely, not because the request is thereby untraceable.

THE GUARD IS INSTALLED BEFORE THE REQUEST IS READ. Every import and every lazy warm-up happens first;
then `install_read_only_guard()` installs a process audit hook that refuses a write-mode open, a
filesystem mutation, a link operation, a subprocess, a native call, and every network syscall at the
interpreter level. The hook cannot be uninstalled, and it is in force for the whole of request
parsing, carrier recognition, inspection, and delivery - which is exactly the window that matters.

BYTECODE EMISSION IS DISABLED INDEPENDENTLY, AND EARLIER. `sys.dont_write_bytecode` is set at the
top of this module, BEFORE the engine is imported, so this transport's first import writes no
bytecode cache in the first place. That is a separate mechanism from the guard, and it is the one
that makes the no-cache claim true; the guard is not what prevents a cache write here, and this
file does not claim it is. Ordering still matters, for a different and narrower reason: import and
first-use machinery is completed before the hook exists, so the guarded window contains the request
path and nothing else, and no refusal inside it can come from anything but the request.

STDOUT CARRIES THE RESPONSE AND NOTHING ELSE. The response is composed in full, serialized in full,
and written in one call. Nothing in the engine prints; a diagnostic goes to stderr; and a failure that
prevents composing a response exits non-zero WITHOUT emitting a partial object, because half a JSON
document is worse than none.

EXIT CODES. 0 — one well-formed response was written (a typed refusal is a well-formed response and a
successful outcome for the transport). 3 — no response could be written.
"""
import io
import json
import os
import sys

sys.dont_write_bytecode = True

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _courseware_gateway as gateway  # noqa: E402

EXIT_OK = 0
EXIT_NO_RESPONSE = 3


def _warm_up():
    """Force every lazy import and codec the request path could reach, BEFORE the guard is installed.

    Not a bytecode argument: `sys.dont_write_bytecode` is already set above, so no import in this
    process attempts a cache write at all. The reason is scope. Import and first-use machinery is
    finished here, before the hook exists, so the guarded window holds the request path and nothing
    else - and any refusal raised inside it is therefore attributable to the request rather than to
    a first-use side effect that merely happened to land under the guard."""
    import yaml
    yaml.load("warm: up\n", Loader=gateway._InertLoader)
    json.loads(json.dumps({"warm": "up"}))
    gateway.strict_json_object(json.dumps({"warm": "up"}))
    "warm".encode("utf-8").decode("utf-8")
    gateway._sha256_bytes(b"warm-up")
    gateway.op_capabilities()


def _emit(response, stream):
    stream.write(json.dumps(response, ensure_ascii=True, sort_keys=False,
                            separators=(",", ":")))
    stream.write("\n")
    stream.flush()


def main(argv):
    if argv:
        # Refused before stdin is touched: this transport accepts nothing on the command line.
        refusal = gateway.GatewayRefusal(
            "unknown_key",
            "this gateway accepts no command-line arguments; the entire request is conveyed on stdin")
        _emit(gateway.refusal_response(refusal), sys.stdout)
        return EXIT_OK

    _warm_up()
    gateway.install_read_only_guard()

    try:
        raw = sys.stdin.buffer.read(gateway.MAX_REQUEST_BYTES + 1)
    except OSError as exc:
        sys.stderr.write("the request could not be read from stdin (%s)\n" % type(exc).__name__)
        return EXIT_NO_RESPONSE

    if len(raw) > gateway.MAX_REQUEST_BYTES:
        _emit(gateway.refusal_response(gateway.GatewayRefusal(
            "limit_exceeded", "the request exceeds the permitted request size",
            {"limitBytes": gateway.MAX_REQUEST_BYTES})), sys.stdout)
        return EXIT_OK

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        _emit(gateway.refusal_response(gateway.GatewayRefusal(
            "malformed_request", "the request is not valid UTF-8")), sys.stdout)
        return EXIT_OK

    # STRICT, not merely valid. `json.loads` accepts a duplicate object key (silently keeping the
    # last), NaN and the infinities, and — through `raw_decode` misuse — a trailing second value.
    # Each of those lets two readers of the same bytes disagree about what was asked for, which is
    # the whole request-smuggling shape, so the engine owns a decoder that refuses all four.
    try:
        payload = gateway.strict_json_object(text)
    except gateway.StrictJSONError as exc:
        _emit(gateway.refusal_response(gateway.GatewayRefusal(
            "malformed_request", str(exc))), sys.stdout)
        return EXIT_OK
    except (ValueError, RecursionError):
        _emit(gateway.refusal_response(gateway.GatewayRefusal(
            "malformed_request", "the request is not one strict JSON object")), sys.stdout)
        return EXIT_OK

    # `handle` answers every caller-caused condition with a typed refusal, so reaching this except
    # means an INTERNAL invariant broke — a guard assertion, or something genuinely unforeseen. The
    # caller still gets one well-formed envelope saying so, because a client that receives nothing is
    # a client that cannot tell "refused" from "crashed". Nothing about the failure is described
    # beyond its type: an internal message is exactly where a path or a fragment of course text would
    # otherwise escape.
    try:
        response = gateway.handle(payload)
    except BaseException as exc:                                           # noqa: BLE001
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        sys.stderr.write("internal failure: %s\n" % type(exc).__name__)
        response = gateway.failure_response("%s escaped the request handler" % type(exc).__name__)

    _emit(response, sys.stdout)
    return EXIT_OK


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        sys.stderr.reconfigure(encoding="utf-8", newline="\n")
    except (AttributeError, io.UnsupportedOperation):  # pragma: no cover - non-reconfigurable stream
        pass
    raise SystemExit(main(sys.argv[1:]))
