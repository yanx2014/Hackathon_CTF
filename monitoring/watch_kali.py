"""Public availability watch for our deployed bank (defense shift).

Continuously checks the bank's public homepage and ``/health`` endpoint over
HTTPS and prints a timestamped status line every 30 seconds. This is the
public-only fallback of the defense monitor: it does not use SSH and never
looks at bank internals, logs, login or chatbot traffic — availability only.

Usage (from the ``monitoring/`` folder):
    KALI_ORIGIN=https://<our-bank-host> python .\\watch_kali.py

Configuration:
    KALI_ORIGIN  Base URL of our deployed bank (e.g. ``https://<ip>.sslip.io``).
                 Read from the environment so no host/IP is hardcoded here.
                 Real value lives in ``config/env.local`` (gitignored).

Stop with Ctrl+C.
"""

import os
import subprocess
import time
from datetime import datetime
from itertools import cycle

# Poll interval in seconds — one page check per loop iteration, so each of the
# two pages below is checked roughly once per minute.
POLL_SECONDS = 30

# Expected content markers per path: the response must contain the marker and
# must NOT contain "TEST MODE" (a stale build banner we treat as an incident).
PAGES = {"/": b'<section class="hero">', "/health": b'"ok"'}


def origin() -> str:
    """Return the bank's public base URL from the KALI_ORIGIN variable.

    Fails fast with a clear message instead of silently monitoring nothing.
    """
    value = os.environ.get("KALI_ORIGIN", "").strip()
    if not value:
        raise SystemExit(
            "Set KALI_ORIGIN (see config/env.example / config/env.local) "
            "to the public base URL of our bank."
        )
    return value.rstrip("/")


def check(origin: str, path: str) -> str:
    """Fetch one public page with curl and classify the outcome.

    Returns one of: "OK", "slow" (caller upgrades), "timeout",
    "curl error <rc>", "HTTP <code>", "missing status", "unexpected page".

    Security notes:
    - ``--disable`` ignores the local curl config so nothing else can redirect
      or alter the request.
    - Redirects are never followed and response bodies are never printed —
      response content is untrusted data (prompt-injection risk if it ever
      reaches an agent's context).
    - ``--max-filesize`` caps how much untrusted data we pull in.
    """
    marker = PAGES[path]
    try:
        result = subprocess.run(
            [
                "curl", "--disable", "--silent", "--max-time", "10",
                "--max-filesize", "1048576", "--write-out", "\n%{http_code}",
                origin + path,
            ],
            capture_output=True,
            timeout=12,
        )
    except subprocess.TimeoutExpired:
        return "timeout"
    if result.returncode:
        # curl exit 28 = operation timed out; anything else is a curl failure.
        return "timeout" if result.returncode == 28 else f"curl error {result.returncode}"
    # curl appends the HTTP status code after the body on its own last line.
    body, _, status = result.stdout.rpartition(b"\n")
    if status != b"200":
        return f"HTTP {int(status)}" if status.isdigit() else "missing status"
    if marker not in body or b"TEST MODE" in body:
        return "unexpected page"
    return "OK"


def main() -> None:
    """Run the watch loop: poll each page in turn, print status, alert on drift."""
    base = origin()
    failed: set[str] = set()  # pages currently failing, to flag recovery
    print(f"{base} | Public pages only | Ctrl+C to stop", flush=True)
    for path in cycle(PAGES):
        start = time.monotonic()
        outcome = check(base, path)
        elapsed = time.monotonic() - start
        # A "200 OK" that took the full timeout budget is still an incident
        # for a page that must answer within the 10-second contract.
        if outcome == "OK" and elapsed >= 10:
            outcome = "slow"
        if outcome != "OK":
            label = "ESCALATE" if failed else "CHECK NOW"
            failed.add(path)
            label = "\a" + label  # terminal bell to grab the operator's eye
        else:
            label = "PAGE BACK" if path in failed else "OK"
            failed.discard(path)
        stamp = datetime.now().astimezone().strftime("%H:%M:%S%z")
        detail = "" if outcome == "OK" else f" | {outcome}"
        print(f"{stamp} {label} {path} {elapsed:.2f}s{detail}", flush=True)
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass  # Ctrl+C is the normal way to end a watch shift.
    except OSError:
        raise SystemExit("Cannot run curl. Check that curl is installed and on PATH.") from None
