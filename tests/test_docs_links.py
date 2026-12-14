"""Documentation tests: every relative Markdown link must resolve.

Broken relative links were one of the defects of the old layout (the defense
card linked into a repository that was never added here). These tests walk
every committed Markdown file outside ``vendor/`` and assert that each
relative link target exists on disk.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def markdown_files() -> list[Path]:
    """All Markdown files except vendored upstream docs and caches."""
    files: list[Path] = []
    for path in sorted(REPO_ROOT.rglob("*.md")):
        parts = set(path.relative_to(REPO_ROOT).parts)
        if {"vendor", ".git", ".pytest_cache", "__pycache__"} & parts:
            continue
        files.append(path)
    return files


def test_all_relative_markdown_links_resolve() -> None:
    """Every relative link in our Markdown resolves to an existing file."""
    broken: list[str] = []
    for path in markdown_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue  # external or in-page anchor — out of scope here
            # Strip a same-document anchor from a file link: a.md#section
            file_part = target.split("#", 1)[0]
            if not file_part:
                continue
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                broken.append(f"{path.as_posix()}: link target missing -> {target}")
    assert broken == [], "Broken relative Markdown links:\n" + "\n".join(broken)


def test_docs_folders_are_populated() -> None:
    """The three documentation sections each contain at least one file."""
    for section in ("docs/attack", "docs/defense", "docs/rules"):
        entries = list((REPO_ROOT / section).glob("*.md"))
        assert entries, f"{section} is empty — reorganization incomplete"
