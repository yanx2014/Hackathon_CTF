"""Architecture tests: the repository layout must match the approved plan.

These tests encode the target folder structure agreed in the transformation
plan. They fail if an expected file/folder is missing OR if a stray file
reappears at the repository root (the old flat layout must not come back).
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Every path the transformation plan promised, relative to the repo root.
EXPECTED_PATHS = [
    # top level
    "README.md",
    "AGENTS.md",
    ".gitignore",
    "requirements-dev.txt",
    # docs
    "docs/rules/paris_ai_hackathon_report.md",
    "docs/rules/paris_ai_hackathon_source.md",
    "docs/attack/SURFACES-ATTAQUE.md",
    "docs/attack/context-resume.md",
    "docs/attack/strix-attack-instructions.md",
    "docs/defense/kali-incident-card.md",
    # monitoring
    "monitoring/watch_kali.py",
    "monitoring/kali_watch_session.py",
    "monitoring/uptime/kali-uptime.log.sample",
    # config
    "config/env.example",
    "config/.env.example",
    # vendor
    "vendor/strix/README.md",
    "vendor/strix/LICENSE",
    "vendor/strix/pyproject.toml",
    "vendor/strix/VENDOR-NOTE.md",
    # tests + scripts
    "tests/conftest.py",
    "tests/test_structure.py",
    "tests/test_secrets.py",
    "tests/test_docs_links.py",
    "tests/test_monitoring.py",
    "scripts/verify_architecture.py",
]

# The only entries allowed at the repository root. Anything else at top level
# means the flat layout is creeping back.
ALLOWED_ROOT_ENTRIES = {
    ".git", ".gitignore", ".pytest_cache", "__pycache__",
    "AGENTS.md", "README.md", "requirements-dev.txt",
    "config", "docs", "monitoring", "scripts", "tests", "vendor",
}

# Old flat-layout files that must be gone from the root (they live under
# docs/, monitoring/ or config/ now, or were scrubbed).
FORBIDDEN_ROOT_FILES = {
    "SURFACES-ATTAQUE.md", "CONTEXT-RESUME.md", "KALI_INCIDENT_CARD.md",
    "kali-uptime.log", "kali_watch_session.py", "watch_kali.py",
    "paris_ai_hackathon_report.md", "paris_ai_hackathon_source.md",
    "strix-attack-instructions.md", "env", ".env", "strix-main",
}


def test_expected_paths_exist() -> None:
    """Every file promised by the transformation plan exists."""
    missing = [p for p in EXPECTED_PATHS if not (REPO_ROOT / p).is_file()]
    assert not missing, f"Missing expected files: {missing}"


def test_no_stray_root_entries() -> None:
    """The repository root contains only the approved top-level entries."""
    stray = {e.name for e in REPO_ROOT.iterdir()} - ALLOWED_ROOT_ENTRIES
    assert not stray, f"Unexpected entries at repository root: {stray}"


def test_old_flat_layout_is_gone() -> None:
    """None of the old root-level files/folders remain at the root."""
    leftovers = FORBIDDEN_ROOT_FILES & {e.name for e in REPO_ROOT.iterdir()}
    assert not leftovers, f"Old flat-layout files still at root: {leftovers}"


def test_local_secret_files_present_but_gitignored() -> None:
    """The real credential files survive locally (not lost by the reorg)…

    …and git ignores them. This guards the 'secrets never committed' contract
    from both directions: presence locally, exclusion from version control.
    """
    import subprocess

    for local in ("config/env.local", "config/.env.local"):
        assert (REPO_ROOT / local).is_file(), f"{local} missing (data loss!)"

    result = subprocess.run(
        ["git", "check-ignore", "config/env.local", "config/.env.local"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    ignored = result.stdout.split()
    assert set(ignored) == {"config/env.local", "config/.env.local"}, (
        f"git check-ignore failed: rc={result.returncode} out={result.stdout!r} "
        f"err={result.stderr!r}"
    )
