"""Standalone repository verification — no pytest required.

Runs the same checks as the test suite (structure, secret scan, Markdown link
resolution, Python compilation) plus a ``git add --dry-run`` audit proving the
gitignored credential files would never be committed. Exits 0 when everything
passes, 1 otherwise.

Usage (from the repository root):
    python scripts/verify_architecture.py
"""

import compileall
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_PATHS = [
    "README.md", "AGENTS.md", ".gitignore", "requirements-dev.txt",
    "docs/rules/paris_ai_hackathon_report.md",
    "docs/rules/paris_ai_hackathon_source.md",
    "docs/attack/SURFACES-ATTAQUE.md",
    "docs/attack/context-resume.md",
    "docs/attack/strix-attack-instructions.md",
    "docs/defense/kali-incident-card.md",
    "monitoring/watch_kali.py",
    "monitoring/kali_watch_session.py",
    "monitoring/uptime/kali-uptime.log.sample",
    "config/env.example", "config/.env.example",
    "vendor/strix/VENDOR-NOTE.md",
    "tests/test_structure.py", "tests/test_secrets.py",
    "tests/test_docs_links.py", "tests/test_monitoring.py",
]

ALLOWED_ROOT_ENTRIES = {
    ".git", ".gitignore", ".pytest_cache", "__pycache__",
    "AGENTS.md", "README.md", "requirements-dev.txt",
    "config", "docs", "monitoring", "scripts", "tests", "vendor",
}

EXCLUDED_DIRS = {".git", "vendor", "__pycache__", ".pytest_cache", ".venv", "logs"}
EXCLUDED_FILES = {
    "config/env.local",
    "config/.env.local",
    # These two files embed the detection patterns themselves.
    "tests/test_secrets.py",
    "scripts/verify_architecture.py",
}

SECRET_PATTERNS = [
    (r"sk-or-v1-[0-9a-zA-Z]+", "OpenRouter API key"),
    (r"\bmbs-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4}\b", "master-bank system token"),
    (r"\bmbu-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4}\b", "master-bank user token"),
    (r"PORTAL_PASSWORD=\S", "portal password"),
    (r"SESSION_SECRET=[A-Za-z0-9_\-]{16,}", "session secret"),
    (r"\bFR76[0-9]{11,}\b", "concrete FR IBAN"),
    (r"\b\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\.sslip\.io\b", "sslip.io target host"),
    (r"\b(?:root@)?\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "raw IPv4 address"),
]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def check_structure(failures: list[str]) -> None:
    print("== 1/5 Structure ==")
    for rel in EXPECTED_PATHS:
        if not (REPO_ROOT / rel).is_file():
            failures.append(f"missing expected file: {rel}")
            print(f"  [FAIL] missing: {rel}")
    stray = {e.name for e in REPO_ROOT.iterdir()} - ALLOWED_ROOT_ENTRIES
    if stray:
        failures.append(f"stray root entries: {stray}")
        print(f"  [FAIL] stray root entries: {sorted(stray)}")
    if not failures:
        print("  [OK] all expected files present, root is clean")


def check_secrets(failures: list[str]) -> None:
    print("== 2/5 Secret scan (published files only) ==")
    hits = 0
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        if rel in EXCLUDED_FILES or EXCLUDED_DIRS & set(path.parts):
            continue
        if path.suffix not in {".md", ".py", ".txt", ".toml", ".yml", ".yaml",
                               ".json", ".spec", ".example", ".log", ".sample"} \
                and path.name not in {".gitignore", "env.example"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern, label in SECRET_PATTERNS:
            for match in re.findall(pattern, text):
                hits += 1
                failures.append(f"{rel}: {label}")
                print(f"  [FAIL] {rel}: {label} ({match[:12]}…)")
    if not hits:
        print("  [OK] no secret-shaped content in any scannable file")


def check_links(failures: list[str]) -> None:
    print("== 3/5 Markdown link resolution (docs, monitoring, vendor note) ==")
    broken = 0
    for path in sorted(REPO_ROOT.rglob("*.md")):
        if EXCLUDED_DIRS & set(path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not (path.parent / file_part).resolve().exists():
                broken += 1
                failures.append(f"{path.as_posix()}: broken link -> {target}")
                print(f"  [FAIL] {path.as_posix()}: broken link -> {target}")
    if not broken:
        print("  [OK] every relative Markdown link resolves")


def check_python(failures: list[str]) -> None:
    print("== 4/5 Python compilation (non-vendored) ==")
    targets = [
        p for p in sorted(REPO_ROOT.rglob("*.py"))
        if not (EXCLUDED_DIRS & set(p.parts))
    ]
    ok = compileall.compile_file
    bad = [p for p in targets if not ok(str(p), quiet=2)]
    for p in bad:
        failures.append(f"compile error: {p.as_posix()}")
        print(f"  [FAIL] compile error: {p.as_posix()}")
    if not bad:
        print(f"  [OK] {len(targets)} Python files compile")


def check_git_staging(failures: list[str]) -> None:
    print("== 5/5 Git staging audit (dry run) ==")
    result = subprocess.run(
        ["git", "add", "-A", "--dry-run"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    if result.returncode != 0:
        failures.append(f"git add --dry-run failed: {result.stderr.strip()}")
        print(f"  [FAIL] git add --dry-run rc={result.returncode}")
        return
    staged = [line.split("'", 1)[-1].rstrip("'") for line in result.stdout.splitlines()]
    leaked = [s for s in staged if s.startswith(("config/env.local", "config/.env.local"))]
    if leaked:
        failures.append(f"gitignored secrets would be staged: {leaked}")
        print(f"  [FAIL] secrets would be committed: {leaked}")
    else:
        print(f"  [OK] {len(staged)} files would be staged; no secret files among them")


def main() -> int:
    print(f"Verifying repository architecture: {REPO_ROOT}\n")
    failures: list[str] = []
    check_structure(failures)
    check_secrets(failures)
    check_links(failures)
    check_python(failures)
    check_git_staging(failures)
    print()
    if failures:
        print(f"RESULT: FAIL — {len(failures)} problem(s):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS — repository architecture verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
