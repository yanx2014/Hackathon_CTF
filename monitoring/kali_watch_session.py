"""SSH-based defense watch: container status + public availability.

Extends the public-only checks of ``watch_kali`` with a single SSH session to
the deployment host. Every 30 seconds it reads, over that one session:

- whether the shared ``tmux`` session exists (the operator console),
- whether the ``bank`` container is running,
- whether the ``caddy`` reverse-proxy container is running,

then alternates public HTTPS requests to the homepage and ``/health``. It never
opens a tmux pane, reads bank logs, or touches login/chatbot/financial data —
container status and liveness alone, per the availability-only defense scope.

Usage (from the ``monitoring/`` folder):
    KALI_ORIGIN=https://<host> KALI_SSH_HOST=root@<ip> KALI_SSH_KEY=<key> \\
        python .\\kali_watch_session.py [--minutes N]

Without ``--minutes``, the watch runs until the shift end below (historical
default: 17:30 Paris on 12 December 2026).

Configuration (all read from the environment so no host/key is hardcoded;
real values live in ``config/env.local``, gitignored):
    KALI_ORIGIN   Public base URL of the bank (used by watch_kali.check).
    KALI_SSH_HOST user@host of the deployment server.
    KALI_SSH_KEY  Path to the SSH private key (default: ~/.ssh/kali_bank).

Output goes both to the console and to ``uptime/kali-uptime.log`` next to this
script (gitignored; see ``kali-uptime.log.sample`` for the format).
"""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import time
from datetime import datetime

from watch_kali import check, origin

# Hard end of the monitored shift (Paris time). Kept as a historical constant;
# pass --minutes for a fresh watch outside the original window.
END = datetime.fromisoformat("2026-12-12T17:30:00+01:00").timestamp()

# Runtime log, written next to this script in monitoring/uptime/.
REPORT = Path(__file__).resolve().parent / "uptime" / "kali-uptime.log"

# Remote status loop executed over SSH. Prints one line per iteration:
# "<tmux> <bank> <caddy>" with each value either "up" or "unknown".
STATUS = r"""
cd /opt/kali-bank || exit 1
while true; do
  tmux has-session -t watch 2>/dev/null && tm=up || tm=unknown
  running=$(docker compose ps --status running --services) || running=''
  printf '%s\n' "$running" | grep -qx bank && bank=up || bank=unknown
  printf '%s\n' "$running" | grep -qx caddy && caddy=up || caddy=unknown
  printf '%s %s %s\n' "$tm" "$bank" "$caddy" || exit
  sleep 30
done
"""


def emit(line: str) -> None:
    """Print one status record and append it to the uptime log."""
    record = f"{datetime.now().astimezone().isoformat(timespec='seconds')} {line}"
    print(record, flush=True)
    # Ensure the uptime directory exists before the first append.
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("a", encoding="utf-8") as file:
        print(record, file=file)


def ssh_command(seconds: int) -> list[str]:
    """Build the ssh.exe argument list for one hardened watch session.

    Hardening choices (each closes a concrete attack path on an untrusted
    network): strict host-key checking pinned to ed25519, no agent forwarding,
    key-only auth, short keepalives to detect a dead link quickly, and a remote
    ``timeout`` so the session can never outlive the shift.
    """
    host = os.environ.get("KALI_SSH_HOST", "").strip()
    key = os.environ.get("KALI_SSH_KEY", str(Path.home() / ".ssh" / "kali_bank"))
    if not host:
        raise SystemExit(
            "Set KALI_SSH_HOST (see config/env.example / config/env.local)."
        )
    return [
        "ssh.exe", "-T",
        "-o", "StrictHostKeyChecking=yes",
        "-o", "HostKeyAlgorithms=ssh-ed25519",
        "-o", "ForwardAgent=no",
        "-o", "IdentitiesOnly=yes",
        "-o", "PasswordAuthentication=no",
        "-o", "ServerAliveInterval=10",
        "-o", "ServerAliveCountMax=2",
        "-o", "ConnectTimeout=10",
        "-i", key,
        host,
        f"timeout {seconds}s sh -c " + shlex.quote(STATUS),
    ]


def main() -> None:
    """Parse arguments, open the SSH watch and correlate both signal sources."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--minutes", type=int, choices=range(1, 121), metavar="1-120",
        help="run a fresh watch for N minutes instead of until the shift end",
    )
    args = parser.parse_args()
    end = time.time() + args.minutes * 60 if args.minutes else END
    seconds = int(end - time.time())
    if not 0 < seconds <= 7200:
        raise SystemExit("Outside the shift. Specify --minutes 1 to 120 for a new watch.")
    base = origin()  # fail fast if KALI_ORIGIN is unset

    with subprocess.Popen(
        ssh_command(seconds), stdout=subprocess.PIPE, text=True
    ) as ssh:
        assert ssh.stdout
        try:
            for i, line in enumerate(ssh.stdout):
                if time.time() >= end:
                    break
                # Validate the remote line before trusting it: exactly three
                # fields, each only "up" or "unknown" — anything else is a
                # protocol error, not a status we can act on.
                states = line.split()
                if len(states) != 3 or not set(states) <= {"up", "unknown"}:
                    emit("Unexpected status format")
                    break
                # Alternate the public page so each endpoint is checked about
                # once a minute while the remote loop ticks every 30 s.
                path = ("/", "/health")[i % 2]
                result = check(base, path)
                level = "OK" if result == "OK" and "unknown" not in states else "ALERT"
                emit(f"{level} tmux={states[0]} bank={states[1]} caddy={states[2]} {path}={result}")
        finally:
            # Never leave the SSH session running behind us.
            if ssh.poll() is None:
                ssh.terminate()
            emit("Watch ended" if time.time() >= end - 2 else "Watch stopped early")


if __name__ == "__main__":
    main()
