#!/usr/bin/env python3
"""curriculum-agent-v3 - the Studio Authoring Bridge TRANSPORT (candidate, v0.1).

ONE REQUEST PER PROCESS. One strict JSON object on stdin; exactly one strict JSON object on stdout;
diagnostics on stderr only. No daemon, no socket, no HTTP listener, no shell, no interactive prompt,
and no resident state of any kind between invocations.

NOTHING IS CONVEYED BY ARGUMENT. This command takes NO command-line arguments at all - no root, no
path, no job id, no operation name, no token, no flag. Anything on the command line is refused
before stdin is read. A command line is broadly readable while the process runs and is commonly
retained in shell history; a request body read from stdin is neither. That is a narrower and
checkable claim than "cannot be captured": stdin content still lives in this process's memory and
could appear in a crash dump, a core file, or a debugger, exactly as any other in-memory data would.

EXACTLY ONE ENVIRONMENT VARIABLE IS READ, and only as an activation-boundary fact:
V3_STUDIO_BRIDGE_SYNTHETIC_EVALUATION. No path, no request content, and no credential is ever
conveyed in the environment.

THE NETWORK GUARD IS INSTALLED BEFORE THE REQUEST IS READ. Every import and lazy warm-up happens
first; then `install_network_guard()` installs a process audit hook that refuses every network
syscall at the interpreter level for the rest of the process. The hook cannot be uninstalled.

WHAT THE GUARD DELIBERATELY DOES NOT BLOCK. Filesystem writes and subprocess creation are NOT
refused, because this bridge exists to drive the Course Draft kernel, which legitimately writes a
draft and runs Quarto. The read-only gateway's stronger claim is therefore NOT made here, and this
file does not imply it. What is claimed is exactly this: THIS TRANSPORT OPENS NO NETWORK CONNECTION,
and every file it writes lies beneath a root the caller declared and the engine re-verified. The
guard covers this process; a child process the kernel starts is governed by the kernel's own rules,
not by this hook, and nothing here claims otherwise.

BYTECODE EMISSION IS DISABLED INDEPENDENTLY, AND EARLIER. `sys.dont_write_bytecode` is set at the
top of this module, BEFORE the engine is imported, so this transport's first import writes no
bytecode cache in the first place.

STDOUT CARRIES THE RESPONSE AND NOTHING ELSE. The response is composed in full, serialized in full,
and written in one call. Nothing in the engine prints; a diagnostic goes to stderr; and a failure
that prevents composing a response exits non-zero WITHOUT emitting a partial object, because half a
JSON document is worse than none.

EXIT CODES. 0 - one well-formed response was written (a typed refusal is a well-formed response and
a successful outcome for the transport). 3 - no response could be written.
"""
import io
import json
import os
import sys

sys.dont_write_bytecode = True

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _studio_authoring_bridge as bridge  # noqa: E402

EXIT_OK = 0
EXIT_NO_RESPONSE = 3


def _warm_up():
    """Force every lazy import and codec the request path could reach, BEFORE the guard exists.

    The reason is scope, not caching: `sys.dont_write_bytecode` above already prevents any cache
    write. Import and first-use machinery is finished here, so the guarded window holds the request
    path and nothing else, and any refusal raised inside it is attributable to the request rather
    than to a first-use side effect that merely happened to land under the guard."""
    import yaml
    yaml.safe_load("warm: up\n")
    import subprocess  # noqa: F401 - the kernel call path, warmed before the guard
    json.loads(json.dumps({"warm": "up"}))
    bridge.strict_json_object(json.dumps({"warm": "up"}))
    "warm".encode("utf-8").decode("utf-8")
    bridge.sha256_bytes(b"warm-up")
    bridge.op_capabilities()


def _emit(response, stream):
    text = json.dumps(response, ensure_ascii=True, sort_keys=False, separators=(",", ":"))
    if len(text.encode("utf-8")) > bridge.MAX_RESPONSE_BYTES:
        # A response that cannot be sent whole is replaced by a well-formed refusal, never truncated
        # into a document that would parse as a smaller, different answer.
        text = json.dumps(bridge.refusal_response(
            str(response.get("requestId") or ""),
            bridge.BridgeRefusal("limit_exceeded",
                                 "the response exceeds the permitted response size",
                                 {"limitBytes": bridge.MAX_RESPONSE_BYTES})),
            ensure_ascii=True, separators=(",", ":"))
    stream.write(text)
    stream.write("\n")
    stream.flush()


def main(argv):
    if argv:
        # Refused before stdin is touched: this transport accepts nothing on the command line.
        _emit(bridge.refusal_response("", bridge.BridgeRefusal(
            "unknown_key",
            "this bridge accepts no command-line arguments; the entire request is conveyed on "
            "stdin")), sys.stdout)
        return EXIT_OK

    _warm_up()
    bridge.install_network_guard()

    try:
        raw = sys.stdin.buffer.read(bridge.MAX_REQUEST_BYTES + 1)
    except OSError as exc:
        sys.stderr.write("the request could not be read from stdin (%s)\n" % type(exc).__name__)
        return EXIT_NO_RESPONSE

    if len(raw) > bridge.MAX_REQUEST_BYTES:
        _emit(bridge.refusal_response("", bridge.BridgeRefusal(
            "limit_exceeded", "the request exceeds the permitted request size",
            {"limitBytes": bridge.MAX_REQUEST_BYTES})), sys.stdout)
        return EXIT_OK

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        _emit(bridge.refusal_response("", bridge.BridgeRefusal(
            "malformed_request", "the request is not valid UTF-8")), sys.stdout)
        return EXIT_OK

    # STRICT, not merely valid: a duplicate key, NaN and the infinities, and a trailing second value
    # each let two readers of the same bytes disagree about what was asked for.
    try:
        payload = bridge.strict_json_object(text)
    except bridge.StrictJSONError as exc:
        _emit(bridge.refusal_response("", bridge.BridgeRefusal("malformed_request", str(exc))),
              sys.stdout)
        return EXIT_OK
    except (ValueError, RecursionError):
        _emit(bridge.refusal_response("", bridge.BridgeRefusal(
            "malformed_request", "the request is not one strict JSON object")), sys.stdout)
        return EXIT_OK

    # `handle` answers every caller-caused condition with a typed refusal, so reaching this except
    # means an INTERNAL invariant broke. The caller still gets one well-formed envelope saying so,
    # because a client that receives nothing cannot tell "refused" from "crashed". Nothing about the
    # failure is described beyond its type: an internal message is exactly where a path or a fragment
    # of course text would otherwise escape.
    try:
        response = bridge.handle(payload)
    except BaseException as exc:                                           # noqa: BLE001
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        sys.stderr.write("internal failure: %s\n" % type(exc).__name__)
        response = bridge.failure_response(
            str(payload.get("requestId") or ""),
            "%s escaped the request handler" % type(exc).__name__)

    _emit(response, sys.stdout)
    return EXIT_OK


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        sys.stderr.reconfigure(encoding="utf-8", newline="\n")
    except (AttributeError, io.UnsupportedOperation):  # pragma: no cover - non-reconfigurable stream
        pass
    raise SystemExit(main(sys.argv[1:]))
