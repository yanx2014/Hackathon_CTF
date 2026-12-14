"""Secret-leak tests: no credential may ever enter a published file.

Scans every file that git could plausibly track (excluding vendored upstream
code, git metadata, caches and the gitignored ``config/*.local`` files) for
known secret shapes: API keys, bank tokens, portal credentials, session
secrets, game-account passwords and deployment host addresses.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Directories never scanned: git internals, upstream vendored code, caches,
# local virtualenvs and the (gitignored) real credential files.
EXCLUDED_DIRS = {".git", "vendor", "__pycache__", ".pytest_cache", ".venv", "logs"}
# Files never scanned: the gitignored credential files, plus the scanner files
# themselves (this test and the standalone verifier necessarily embed the
# detection patterns, which would otherwise trip their own alarms).
EXCLUDED_FILES = {
    "config/env.local",
    "config/.env.local",
    "tests/test_secrets.py",
    "scripts/verify_architecture.py",
}

# Text file extensions worth scanning.
SCAN_SUFFIXES = {".md", ".py", ".txt", ".toml", ".yml", ".yaml", ".json", ".spec", ".example", ".sample"}
SCAN_NAMES = {".gitignore", "env.example"}

# --- Forbidden secret patterns -------------------------------------------
# Each entry: (pattern, human explanation).
SECRET_PATTERNS = [
    (r"sk-or-v1-[0-9a-zA-Z]+", "OpenRouter API key"),
    (r"\bmbs-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4}\b", "master-bank system token"),
    (r"\bmbu-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4}\b", "master-bank user token"),
    (r"PORTAL_PASSWORD=\S", "organizer portal password value"),
    (r"SESSION_SECRET=[A-Za-z0-9_\-]{16,}", "session signing secret value"),
    (r"LLM_API_KEY=\S", "LLM API key value"),
    (r"BANK_(?:TOKEN|PASS)_[A-Z_]+=\S", "bank account credential value"),
    (r"\bFR76[0-9]{11,}\b", "concrete FR IBAN (team/account identifiers)"),
    (r"\b\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\.sslip\.io\b", "sslip.io target host"),
    (r"\b(?:root@)?\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "raw IPv4 address"),
]

# The concrete game-account passwords that once sat in committed docs.
FORBIDDEN_LITERALS = [
    "t9euy-343qa", "6dfax-tzsyn", "p62m9-kqq24", "9kccc-22de7",
    "encup-ykh7x", "8wbc9-g2e7h", "gprcp-kdcmm", "k9mk7-esqs9",
    "y6fzg-dzc3k", "dkzuu-vuc7t", "jvdvt-aze4v", "3sdnv-82ud2",
    "P4ZvT1rA8syv", "vmoe1tVOcKPUm0s9",
]


def scannable_files() -> list[Path]:
    """Yield every candidate file git could track, minus exclusions."""
    found: list[Path] = []
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        if rel in EXCLUDED_FILES:
            continue
        if EXCLUDED_DIRS & set(path.relative_to(REPO_ROOT).parts):
            continue
        if path.suffix in SCAN_SUFFIXES or path.name in SCAN_NAMES:
            found.append(path)
    return found


def test_no_secret_patterns_in_published_files() -> None:
    """No known secret shape appears in any scannable file."""
    violations: list[str] = []
    for path in scannable_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:  # unreadable file — report rather than skip
            violations.append(f"{path}: unreadable ({exc})")
            continue
        for pattern, label in SECRET_PATTERNS:
            for match in re.findall(pattern, text):
                violations.append(f"{path.as_posix()}: {label} ({match[:12]}…)")
    assert not violations, "Secret-shaped content found:\n" + "\n".join(violations)


def test_no_game_account_passwords_anywhere() -> None:
    """The literal game-account passwords never appear in any scannable file."""
    violations: list[str] = []
    for path in scannable_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for literal in FORBIDDEN_LITERALS:
            if literal in text:
                violations.append(f"{path.as_posix()}: contains {literal!r}")
    assert not violations, "Forbidden literal secrets found:\n" + "\n".join(violations)


def test_example_files_are_placeholder_only() -> None:
    """The *.example templates carry no real values — only empty or generic ones."""
    for example in ("config/env.example", "config/.env.example"):
        text = (REPO_ROOT / example).read_text(encoding="utf-8")
        # Every assignment must be empty, or a documented placeholder/generic URL.
        for match in re.finditer(r"^([A-Z_]+)=(.*)$", text, re.MULTILINE):
            _key, value = match.group(1), match.group(2).strip()
            if not value:
                continue
            # Allowed non-empty values: comments, generic URLs, flags, numbers,
            # relative paths and the model id (none are secrets).
            allowed_prefixes = ("#", "https://", "http://", "true", "strict", "openrouter/", "prompts/")
            allowed_markers = ("python -c", "generate", "toy", "logs", "3", "6", "1000")
            ok = any(value.startswith(p) for p in allowed_prefixes) or any(
                m in value for m in allowed_markers
            )
            assert ok, f"{example}: suspicious non-empty value for {_key}"
