#!/usr/bin/env python3
"""_render_probe — measure a LOCALLY rendered page's layout in a headless browser, read-only.

WHY IT EXISTS. A responsive defect is a LAYOUT fact: a page can pass every byte-level scan and still
push its hero and half its prose past the right edge of a narrow viewport. Screenshots do not settle it
either — Chromium clips a capture to the viewport, so a clipped page and a clean one produce the same
image size. The only honest measurement is the browser's own box geometry, so this module drives a
headless Chromium over the DevTools protocol and reports `document.scrollWidth` against
`clientWidth` plus every element whose box crosses the viewport.

WHAT IT WRITES, STATED TRUTHFULLY. It is not a renderer, not part of any production path, and not a
certification. It DOES create a temporary browser profile directory of its own (removed before it
returns, and a profile it cannot remove is an error, not a shrug), and the internal
`_drive(..., capture_to=<path>)` seam DOES write a screenshot to the destination a caller names.
There is deliberately no public `capture()` wrapper: nothing in the repository needs one, and adding
an API purely to make a stale sentence true is how surface area grows without a reason. The honest
boundary is narrower than "writes nothing": it never writes the governed repository, a course tree,
or any approval/lifecycle state — the only bytes it produces are its own temporary profile and
whatever destination a caller explicitly names. Rendered accessibility conformance and visual
quality remain human-reserved.

WINDOWS CLEANUP, STATED PLAINLY. `_sweep_by_profile` runs an INTERNAL PowerShell subprocess as a
profile-scoped fallback, matching only this call's exact --user-data-dir. That is an implementation
detail of this probe: the normal Course Draft interface never asks a user to run PowerShell, and
nothing in the approval path does either.

PROCESS-CLEANUP EVIDENCE FAILS CLOSED. Whether cleanup actually reclaimed what this probe launched is
MEASURED, never assumed, and no value here means "unknown". On Windows `profile_process_count` returns a
count only after a successful query and raises `ProbeFailure` for every other outcome. Off Windows that
counter does not exist at all; the question is asked of the process group `start_new_session=True` gives
the browser alone (`owned_process_group`, `owned_group_is_live`), and never of this process's own group.
The counter used to answer -1 whenever it could not measure, and -1 satisfies both "something was running
before cleanup" and "nothing was running after" — so a cleanup that measured nothing reported success.

TWO FAILURE KINDS, DELIBERATELY NOT ONE. `BrowserUnavailable` means exactly one thing: no compatible
Chromium-family browser is installed, which is a genuine environment prerequisite and the ONLY
condition a caller may treat as a skip. Everything else — a browser that fails to launch, DevTools that
never publishes a port, a WebSocket handshake or protocol error, a timeout, a malformed response, a
failed screenshot, a profile that cannot be removed — raises `ProbeFailure` and is a real error. A
malfunctioning probe must never be able to disguise itself as an absent one.
"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import tempfile
import time
import urllib.request

BROWSER_CANDIDATES = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/usr/bin/chromium", "/usr/bin/google-chrome", "/usr/bin/chromium-browser",
)


class ProbeError(RuntimeError):
    """Base for everything this module raises."""


class BrowserUnavailable(ProbeError):
    """NO COMPATIBLE BROWSER IS INSTALLED — the one and only skippable condition.

    Raised by browser DISCOVERY and by nothing else. A caller may translate this, and only this, into a
    governed prerequisite-unavailable skip.
    """


class ProbeFailure(ProbeError):
    """An installed browser, or this probe, MALFUNCTIONED — never a skip, always an error.

    Launch failures, DevTools discovery failures, WebSocket handshake and protocol errors, timeouts,
    malformed responses, screenshot failures, and cleanup failures all land here. If the environment
    could have run the case and did not, that is a defect to see, not a prerequisite to excuse.
    """


BROWSER_ABSENT_REASON = "no compatible Chromium-family browser is installed on this machine"


def find_browser():
    """The installed browser, or BrowserUnavailable. Discovery is the ONLY source of that exception."""
    for candidate in BROWSER_CANDIDATES:
        if os.path.isfile(candidate):
            return candidate
    for name in ("chromium", "google-chrome", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    raise BrowserUnavailable(BROWSER_ABSENT_REASON)


# --- a minimal RFC 6455 client: one connection, text frames, no extensions ---------------------------
class _Socket:
    def __init__(self, url, timeout=30):
        rest = url.split("://", 1)[1]
        hostport, _, path = rest.partition("/")
        host, _, port = hostport.partition(":")
        self.sock = socket.create_connection((host, int(port or 80)), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        handshake = (
            "GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
            "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, hostport, key))
        self.sock.sendall(handshake.encode())
        buffer = b""
        while b"\r\n\r\n" not in buffer:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ProbeFailure("the browser closed the debugging connection during handshake")
            buffer += chunk
        expected = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        if expected.lower() not in buffer.decode("latin-1").lower():
            raise ProbeFailure("the debugging endpoint did not complete a WebSocket handshake")
        self.rest = buffer.split(b"\r\n\r\n", 1)[1]

    def send(self, payload):
        data = payload.encode()
        header = bytearray([0x81])
        mask = os.urandom(4)
        length = len(data)
        if length < 126:
            header.append(0x80 | length)
        elif length < (1 << 16):
            header.append(0x80 | 126)
            header += struct.pack(">H", length)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", length)
        header += mask
        self.sock.sendall(bytes(header) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _read(self, count):
        while len(self.rest) < count:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ProbeFailure("the browser closed the debugging connection")
            self.rest += chunk
        out, self.rest = self.rest[:count], self.rest[count:]
        return out

    def recv(self):
        while True:
            first, second = self._read(2)
            opcode = first & 0x0F
            length = second & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._read(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._read(8))[0]
            payload = self._read(length)
            if opcode == 0x1:
                return payload.decode("utf-8", "replace")
            if opcode == 0x8:
                raise ProbeFailure("the browser closed the debugging connection")

    def close(self):
        with contextlib.suppress(OSError):
            self.sock.close()


MEASURE_JS = r"""
(function () {
  var de = document.documentElement;
  var vw = de.clientWidth;
  var out = {scrollWidth: de.scrollWidth, clientWidth: vw,
             bodyScrollWidth: document.body ? document.body.scrollWidth : 0, offenders: []};
  var all = document.querySelectorAll('*');
  for (var i = 0; i < all.length; i++) {
    var el = all[i], r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    var cs = window.getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') continue;
    if (r.right > vw + 0.5 || r.left < -0.5) {
      var id = el.tagName.toLowerCase();
      if (el.id) id += '#' + el.id;
      if (el.className && typeof el.className === 'string' && el.className.trim()) {
        id += '.' + el.className.trim().split(/\s+/).slice(0, 3).join('.');
      }
      out.offenders.push({el: id, left: Math.round(r.left), right: Math.round(r.right),
                          width: Math.round(r.width)});
    }
  }
  out.offenderCount = out.offenders.length;
  out.offenders = out.offenders.slice(0, 12);
  function box(sel) {
    var e = document.querySelector(sel);
    if (!e) return null;
    var b = e.getBoundingClientRect();
    return {left: Math.round(b.left), right: Math.round(b.right), width: Math.round(b.width)};
  }
  out.hero = box('.course-hero-img');
  out.title = box('h1.course-landing-title');
  out.subtitle = box('.course-landing-subtitle');
  out.footer = box('.nav-footer') || box('footer');
  out.toc = box('#TOC');
  return JSON.stringify(out);
})()
"""


def measure(page_url, width=390, height=1400, mobile=True, timeout=40):
    """Layout facts for ONE local page at ONE viewport width. Raises BrowserUnavailable only when none is installed; ProbeFailure otherwise."""
    return _drive(page_url, width, height, mobile, timeout)


def _drive(page_url, width, height, mobile, timeout, capture_to=None, full_page=True):
    """One headless session: emulate the viewport, navigate, then measure and/or capture."""
    browser = find_browser()
    profile = tempfile.mkdtemp(prefix="cd-render-probe-")
    # THE PROFILE IS OWNED FROM THE MOMENT IT EXISTS. Launching is inside the guard because a Popen
    # that raises would otherwise strand the directory this call created — the leak is not only in the
    # long-running path, it is in the one that never got started.
    try:
        proc = subprocess.Popen(
            [browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
             "--disable-extensions", "--remote-debugging-port=0",
             "--user-data-dir=%s" % profile, "about:blank"],
            **_launch_kwargs())
    except OSError as exc:
        _remove_owned_profile(profile)
        raise ProbeFailure("the installed browser at %s could not be launched (%s)"
                           % (browser, " ".join(str(exc).split())[:160]))
    port_file = os.path.join(profile, "DevToolsActivePort")
    connection = None
    try:
        port = None
        for _ in range(200):
            if os.path.isfile(port_file):
                with contextlib.suppress(OSError, ValueError):
                    port = int(open(port_file, encoding="utf-8").read().splitlines()[0])
                if port:
                    break
            time.sleep(0.1)
        if not port:
            raise ProbeFailure("the headless browser never published a debugging port")
        # Newer Chromium requires PUT for /json/new, so drive the about:blank tab the launch already
        # opened: it is listed by /json/list and needs no target creation at all.
        target = None
        for _ in range(50):
            listing = json.loads(urllib.request.urlopen(
                "http://127.0.0.1:%d/json/list" % port, timeout=timeout).read().decode())
            pages = [t for t in listing
                     if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
            if pages:
                target = pages[0]
                break
            time.sleep(0.1)
        if target is None:
            raise ProbeFailure("the headless browser exposed no debuggable page target")
        connection = _Socket(target["webSocketDebuggerUrl"], timeout=timeout)

        counter = {"n": 0}

        def call(method, params=None):
            counter["n"] += 1
            ident = counter["n"]
            connection.send(json.dumps({"id": ident, "method": method, "params": params or {}}))
            deadline = time.time() + timeout
            while time.time() < deadline:
                message = json.loads(connection.recv())
                if message.get("id") == ident:
                    if "error" in message:
                        raise ProbeFailure("devtools %s failed: %s" % (method, message["error"]))
                    return message.get("result") or {}
            raise ProbeFailure("devtools %s timed out" % method)

        call("Page.enable")
        call("Emulation.setDeviceMetricsOverride",
             {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": bool(mobile)})
        call("Page.navigate", {"url": page_url})
        time.sleep(2.0)
        call("Runtime.enable")
        result = call("Runtime.evaluate", {"expression": MEASURE_JS, "returnByValue": True})
        value = ((result.get("result") or {}).get("value")) or "{}"
        facts = json.loads(value)
        facts["viewport"] = width
        facts["overflow"] = int(facts.get("scrollWidth", 0)) - int(facts.get("clientWidth", 0))
        if capture_to:
            params = {"format": "png"}
            if full_page:
                params["captureBeyondViewport"] = True
                metrics = call("Page.getLayoutMetrics")
                content = metrics.get("cssContentSize") or metrics.get("contentSize") or {}
                params["clip"] = {"x": 0, "y": 0, "width": float(width),
                                  "height": float(content.get("height") or height), "scale": 1}
            shot = call("Page.captureScreenshot", params)
            os.makedirs(os.path.dirname(os.path.abspath(capture_to)), exist_ok=True)
            with open(capture_to, "wb") as fh:
                fh.write(base64.b64decode(shot["data"]))
            facts["screenshot"] = os.path.abspath(capture_to)
        return facts
    except ProbeError:
        # already classified — absence stays absence, failure stays failure
        raise
    except Exception as exc:  # noqa: BLE001
        # EVERY other way this session can go wrong is a PROBE FAILURE, never a raw exception and never
        # a prerequisite: a DevTools HTTP error, a socket error, a malformed response, a timeout, a
        # screenshot error. Letting one escape unclassified is how a broken environment gets mistaken
        # for an unequipped one by a caller that only knows the two Probe kinds.
        raise ProbeFailure("the render probe failed against an installed browser (%s: %s)"
                           % (type(exc).__name__, " ".join(str(exc).split())[:160]))
    finally:
        _shutdown(connection, proc, profile)


def _launch_kwargs(posix=None):
    """Popen keywords for the browser launch.

    ON NON-WINDOWS the browser is launched into its OWN SESSION. Without that, Popen leaves the child in
    the CALLER's process group, and a later `killpg` would signal the validator itself — the cleanup
    would take down the very run that asked for it. `start_new_session=True` makes the group the
    browser's alone, which is what makes group termination safe to use at all.

    ON WINDOWS nothing is added: there are no process groups in this sense, and termination goes through
    the launched PID's own tree instead. `posix` exists so the shape can be asserted from either
    platform without signalling anything.
    """
    kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    is_posix = (os.name != "nt") if posix is None else bool(posix)
    if is_posix:
        kwargs["start_new_session"] = True
    return kwargs


def _owned_group(pid):
    """The process group that belongs to the BROWSER ALONE, or None when there is no such group.

    The guard that matters: if the child somehow shares this process's group — a failed
    `start_new_session`, an unexpected platform — this returns None and nothing is signalled. The
    cleanup path may only ever end a group the browser owns exclusively.
    """
    if os.name == "nt" or not pid:
        return None
    try:
        group = os.getpgid(pid)
        if group == os.getpgid(0):
            return None
    except (OSError, AttributeError):
        return None
    return group


def _terminate_owned_tree(proc, profile):
    """End the process tree THIS invocation launched, and nothing else.

    Chromium spawns renderer, GPU, and utility CHILDREN. Terminating only the parent leaves them
    holding the profile directory open, so removal fails and both processes and gigabytes accumulate.
    Termination is scoped two ways and never broader: by the launched PID's own tree, and — as a
    belt-and-braces sweep — only by processes whose command line carries THIS call's exact
    --user-data-dir. Unrelated Edge or Chromium sessions are never inspected for termination and never
    touched.
    """
    pid = getattr(proc, "pid", None)
    if pid:
        if os.name == "nt":
            # /T ends the tree rooted at OUR pid; nothing outside that tree is a candidate.
            with contextlib.suppress(Exception):
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        else:
            group = _owned_group(pid)
            if group is not None:
                with contextlib.suppress(Exception):
                    os.killpg(group, signal.SIGTERM)
    with contextlib.suppress(Exception):
        proc.terminate()
    with contextlib.suppress(Exception):
        proc.wait(timeout=15)
    with contextlib.suppress(Exception):
        proc.kill()
        proc.wait(timeout=10)
    _sweep_by_profile(profile)


def _sweep_by_profile(profile):
    """Windows fallback: end only processes whose command line names THIS exact profile directory."""
    if os.name != "nt" or not profile:
        return
    script = (
        "$p = [regex]::Escape('%s'); "
        "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe' or Name='chrome.exe'\" | "
        "Where-Object { $_.CommandLine -match $p } | "
        "ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {} }"
    ) % profile.replace("'", "''")
    with contextlib.suppress(Exception):
        subprocess.run(["powershell", "-NoProfile", "-Command", script],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)


POWERSHELL_CANDIDATES = ("powershell", "pwsh")


def _powershell():
    """The PowerShell this module will run for its Windows process query, or ProbeFailure.

    There is no silent fallback: a machine that cannot run the query cannot answer whether anything
    still holds the profile, and an UNANSWERABLE cleanup question is a failure, not a clean result.
    """
    for name in POWERSHELL_CANDIDATES:
        found = shutil.which(name)
        if found:
            return found
    raise ProbeFailure("no PowerShell executable (%s) is available to ask which processes still hold "
                       "the probe's profile — an unanswerable cleanup question is a FAILURE, never a "
                       "count of zero" % ", ".join(POWERSHELL_CANDIDATES))


def _parse_process_count(text, profile):
    """The NONNEGATIVE count a successful query printed, or ProbeFailure. No sentinel exists.

    Separated from the query so that every way output can be useless — empty, non-numeric, negative —
    has one and only one outcome, and so those refusals can be exercised directly on any platform.
    """
    stripped = (text or "").strip()
    if not stripped:
        raise ProbeFailure("the process query for %s printed nothing, so how many processes hold the "
                           "profile is UNKNOWN — an unknown count is a failure, not a zero" % profile)
    try:
        count = int(stripped.splitlines()[0].strip())
    except ValueError:
        raise ProbeFailure("the process query for %s printed %r, which is not a count — malformed "
                           "output is a failure, not a zero" % (profile, stripped[:120]))
    if count < 0:
        raise ProbeFailure("the process query for %s reported a NEGATIVE count (%d), which is not a "
                           "number of processes — a sentinel is never evidence about cleanup"
                           % (profile, count))
    return count


def profile_process_count(profile):
    """How many live processes reference THIS EXACT profile, ON WINDOWS. READ-ONLY: it kills nothing.

    Why it matters more than the launched PID on Windows: `msedge.exe` here behaves as a LAUNCHER —
    it exits with status 0 within a fraction of a second and hands the real browser off to a detached
    process that is NOT in the launcher's tree. So `taskkill /T` on the returned pid reclaims very
    little, and "the process we started has exited" is nearly free of information. What actually
    settles whether anything was left running is this: does any process still hold the profile.

    IT FAILS CLOSED. A missing PowerShell, a nonzero exit, a timeout, any other query error, and empty
    or malformed output all raise `ProbeFailure`; a count is returned only after a query that actually
    succeeded. OFF WINDOWS THIS COUNTER DOES NOT EXIST and asking raises too — the unsupported platform
    verifies cleanup through the browser's own process group instead, and must never be able to pass by
    asking a question this function cannot answer there.
    """
    if not profile:
        raise ProbeFailure("a profile process count was requested for no profile at all")
    if os.name != "nt":
        raise ProbeFailure(
            "the Windows profile process counter was asked for on os.name=%r, where it can measure "
            "nothing — cleanup is verified there through the browser's OWN process group "
            "(owned_process_group / owned_group_is_live), never through this counter" % os.name)
    powershell = _powershell()
    script = (
        "$p = [regex]::Escape('%s'); "
        "@(Get-CimInstance Win32_Process -Filter \"Name='msedge.exe' or Name='chrome.exe'\" | "
        "Where-Object { $_.CommandLine -match $p }).Count"
    ) % profile.replace("'", "''")
    # PowerShell writes redirected output in the console's code page ([Console]::OutputEncoding, the OEM code page
    # unless someone changed it), so it is decoded with Python's Windows-only "oem" codec, not the ANSI locale codec,
    # which leaves five bytes undefined. The count itself is ASCII digits under any code page; replacement keeps a
    # non-ASCII error message from becoming a decode error misreported as an unrun query.
    try:
        out = subprocess.run([powershell, "-NoProfile", "-Command", script],
                             capture_output=True, text=True, encoding="oem", errors="replace", timeout=60)
    except Exception as exc:  # noqa: BLE001
        raise ProbeFailure("the process query for %s could not be run (%s: %s) — an unrun query is a "
                           "failure, not a count of zero"
                           % (profile, type(exc).__name__, " ".join(str(exc).split())[:160]))
    if out.returncode != 0:
        raise ProbeFailure("the process query for %s exited %s (%s) — a failed query is a failure, not "
                           "a count of zero"
                           % (profile, out.returncode, " ".join((out.stderr or "").split())[:160]))
    return _parse_process_count(out.stdout, profile)


def owned_process_group(pid):
    """The process group the BROWSER OWNS EXCLUSIVELY, read BEFORE cleanup — POSIX only.

    The fail-closed twin of the `_owned_group` termination guard. That guard answers "is it safe to
    signal?" and returns None for anything doubtful, which is right for signalling and wrong for
    evidence: a cleanup verified against None would verify nothing at all. This answers "which group is
    the evidence about?" and RAISES whenever that cannot be established — including when the child turns
    out to share THIS process's group, which is both an isolation defect and a group this module will
    neither inspect nor signal.
    """
    if os.name == "nt":
        raise ProbeFailure("POSIX process-group evidence was asked for on Windows, where the profile "
                           "process count is the measurement instead")
    if not pid:
        raise ProbeFailure("a browser process group was requested for an absent pid, so no group is "
                           "known and no cleanup can be verified against one")
    try:
        group = os.getpgid(pid)
        own = os.getpgid(0)
    except Exception as exc:  # noqa: BLE001
        raise ProbeFailure("the browser's process group could not be read (%s: %s) — an undetermined "
                           "group is a FAILURE, never a clean cleanup"
                           % (type(exc).__name__, " ".join(str(exc).split())[:160]))
    if group == own:
        raise ProbeFailure("the browser landed in THIS process's group (%d): start_new_session did not "
                           "take effect, so there is no browser-owned group to measure — and the "
                           "validator's own group is never this module's to inspect or signal" % group)
    return group


def owned_group_is_live(group):
    """True while ANY process remains in the browser's OWN group — POSIX only, and it signals nothing.

    Signal 0 delivers no signal; it asks the kernel whether the group still has members, which is
    exactly the post-cleanup question. EPERM means members exist that this process may not signal —
    still live, never a pass. Every other outcome leaves the state UNDETERMINED and raises, because "I
    could not tell" must not read as "nothing is left". The own-group guard is repeated here on purpose:
    this process's own group is never inspected, not even to ask a question about it.
    """
    if os.name == "nt":
        raise ProbeFailure("POSIX process-group evidence was asked for on Windows, where the profile "
                           "process count is the measurement instead")
    if not group:
        raise ProbeFailure("no browser-owned process group was recorded, so cleanup cannot be verified")
    try:
        own = os.getpgid(0)
    except Exception as exc:  # noqa: BLE001
        raise ProbeFailure("this process's own group could not be read (%s), so the guard that keeps it "
                           "out of scope cannot be honoured" % type(exc).__name__)
    if group == own:
        raise ProbeFailure("refusing to inspect this process's OWN group (%d) — the validator's group "
                           "is never the browser's evidence" % group)
    try:
        os.killpg(group, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except Exception as exc:  # noqa: BLE001
        raise ProbeFailure("the browser-owned group %s could not be inspected (%s: %s) — an "
                           "undetermined group is a FAILURE, never a clean cleanup"
                           % (group, type(exc).__name__, " ".join(str(exc).split())[:160]))
    return True


def _remove_owned_profile(profile, attempts=12):
    """Remove the profile this call owns. Returns True, or False when it genuinely will not go."""
    for index in range(attempts):
        shutil.rmtree(profile, ignore_errors=True)
        if not os.path.isdir(profile):
            return True
        time.sleep(0.25 * (index + 1))
    shutil.rmtree(profile, ignore_errors=True)
    return not os.path.isdir(profile)


def _shutdown(connection, proc, profile):
    """Close the session and leave NOTHING behind — no stray process, no profile directory.

    A profile that survives bounded cleanup is SURFACED as a ProbeFailure rather than ignored: a probe
    that quietly leaks is exactly the defect this seam exists to prevent, and hiding it would make the
    next leak invisible too.
    """
    if connection:
        # the polite path first: a browser that closes itself releases its own handles cleanly
        with contextlib.suppress(Exception):
            connection.send(json.dumps({"id": 999999, "method": "Browser.close", "params": {}}))
            time.sleep(0.4)
        connection.close()
    _terminate_owned_tree(proc, profile)
    if not _remove_owned_profile(profile):
        raise ProbeFailure("the probe's own temporary browser profile could not be removed: %s — a "
                           "profile left behind is a leak, not an acceptable outcome" % profile)


def page_url(site_dir, page_rel):
    return "file:///" + os.path.abspath(os.path.join(site_dir, *page_rel.split("/"))).replace("\\", "/")


if __name__ == "__main__":
    import sys
    site = sys.argv[1]
    for rel, w in (("index.html", 390), ("notes/unit-01.html", 390),
                   ("index.html", 1440), ("notes/unit-01.html", 1440)):
        try:
            facts = measure(page_url(site, rel), width=w)
        except BrowserUnavailable as exc:
            print("SKIP %s @ %d: %s" % (rel, w, exc))
            continue
        print("=== %s @ %dpx ===" % (rel, w))
        print("   scrollWidth=%(scrollWidth)s clientWidth=%(clientWidth)s overflow=%(overflow)+d"
              % facts)
        for key in ("hero", "title", "subtitle", "footer", "toc"):
            if facts.get(key):
                print("   %-9s left=%d right=%d width=%d"
                      % (key, facts[key]["left"], facts[key]["right"], facts[key]["width"]))
        print("   offenders=%s" % facts.get("offenderCount"))
        for off in facts.get("offenders", []):
            print("      %(el)s left=%(left)d right=%(right)d width=%(width)d" % off)
