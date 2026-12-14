"""Monitoring unit tests: the watch logic, with curl fully mocked.

``watch_kali.check`` shells out to curl; these tests monkeypatch
``subprocess.run`` so the classification logic (status parsing, markers,
timeouts, curl errors) is verified without touching the network.
``kali_watch_session`` is tested for its SSH command construction and log
writing, again without any real SSH session.
"""

import subprocess
from types import SimpleNamespace
from unittest import mock

import pytest

import watch_kali
from watch_kali import check, origin


def run_result(stdout: bytes = b"", returncode: int = 0) -> mock.MagicMock:
    """Build a fake subprocess.CompletedProcess as curl would produce it."""
    return SimpleNamespace(stdout=stdout, returncode=returncode)


class TestCheck:
    """Classification of a single public page check."""

    def test_ok_when_marker_present(self, monkeypatch) -> None:
        body = b'<html><section class="hero">x</section></html>'
        fake = run_result(stdout=body + b"\n200")
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/") == "OK"

    def test_unexpected_page_when_marker_missing(self, monkeypatch) -> None:
        fake = run_result(stdout=b"<html>empty</html>\n200")
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/") == "unexpected page"

    def test_test_mode_banner_is_an_incident(self, monkeypatch) -> None:
        body = b"<section class=\"hero\">TEST MODE</section>"
        fake = run_result(stdout=body + b"\n200")
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/") == "unexpected page"

    def test_http_error_status_reported(self, monkeypatch) -> None:
        fake = run_result(stdout=b"nope\n503")
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/health") == "HTTP 503"

    def test_missing_status_reported(self, monkeypatch) -> None:
        fake = run_result(stdout=b"no trailing status")
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/health") == "missing status"

    def test_curl_timeout_returncode(self, monkeypatch) -> None:
        fake = run_result(returncode=28)
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/") == "timeout"

    def test_other_curl_error_returncode(self, monkeypatch) -> None:
        fake = run_result(returncode=6)
        monkeypatch.setattr(subprocess, "run", mock.MagicMock(return_value=fake))
        assert check("https://bank.example", "/") == "curl error 6"

    def test_subprocess_timeout_is_timeout(self, monkeypatch) -> None:
        def raise_timeout(*_a, **_k):
            raise subprocess.TimeoutExpired(cmd="curl", timeout=12)

        monkeypatch.setattr(subprocess, "run", raise_timeout)
        assert check("https://bank.example", "/") == "timeout"

    def test_curl_never_follows_or_prints_bodies(self, monkeypatch) -> None:
        """The curl call must stay hardened: --disable, no -L, silent."""
        fake = run_result(stdout=b"<section class=\"hero\"></section>\n200")
        run = mock.MagicMock(return_value=fake)
        monkeypatch.setattr(subprocess, "run", run)
        check("https://bank.example", "/")
        argv = run.call_args.args[0]
        assert "--disable" in argv and "--silent" in argv
        assert "-L" not in argv and "--location" not in argv
        assert argv[-1] == "https://bank.example/"


class TestOrigin:
    """KALI_ORIGIN handling — no host is hardcoded anymore."""

    def test_missing_origin_fails_fast(self, monkeypatch) -> None:
        monkeypatch.delenv("KALI_ORIGIN", raising=False)
        with pytest.raises(SystemExit, match="KALI_ORIGIN"):
            origin()

    def test_origin_trailing_slash_stripped(self, monkeypatch) -> None:
        monkeypatch.setenv("KALI_ORIGIN", "https://bank.example/")
        assert origin() == "https://bank.example"


class TestKaliWatchSession:
    """SSH watch session: command construction and log emission."""

    def test_ssh_command_uses_env_host_and_key(self, monkeypatch) -> None:
        import kali_watch_session

        monkeypatch.setenv("KALI_SSH_HOST", "operator@bank-internal.example")
        monkeypatch.setenv("KALI_SSH_KEY", r"C:\keys\watch_key")
        argv = kali_watch_session.ssh_command(600)
        assert argv[0] == "ssh.exe"
        # "-i <key>" pair must be present and point at the configured key.
        key_index = argv.index("-i")
        assert argv[key_index + 1] == r"C:\keys\watch_key"
        assert "operator@bank-internal.example" in argv
        # Remote command is the final argument and is time-bounded.
        assert "timeout 600s" in argv[-1]
        # Hardening flags must all be present.
        joined = " ".join(argv)
        for flag in (
            "StrictHostKeyChecking=yes", "ForwardAgent=no",
            "PasswordAuthentication=no", "IdentitiesOnly=yes",
        ):
            assert flag in joined, f"missing SSH hardening flag {flag}"
        # Remote command is time-bounded.
        assert "timeout 600s" in joined

    def test_missing_ssh_host_fails_fast(self, monkeypatch) -> None:
        import kali_watch_session

        monkeypatch.delenv("KALI_SSH_HOST", raising=False)
        with pytest.raises(SystemExit, match="KALI_SSH_HOST"):
            kali_watch_session.ssh_command(60)

    def test_emit_appends_to_uptime_log(self, monkeypatch, tmp_path) -> None:
        import kali_watch_session

        log = tmp_path / "uptime" / "kali-uptime.log"
        monkeypatch.setattr(kali_watch_session, "REPORT", log)
        kali_watch_session.emit("OK tmux=up bank=up caddy=up /=OK")
        kali_watch_session.emit("ALERT bank=unknown")
        content = log.read_text(encoding="utf-8")
        assert "OK tmux=up bank=up caddy=up /=OK" in content
        assert "ALERT bank=unknown" in content

    def test_report_points_into_monitoring_uptime(self) -> None:
        import kali_watch_session

        expected = (
            kali_watch_session.Path(kali_watch_session.__file__).resolve().parent
            / "uptime" / "kali-uptime.log"
        )
        assert kali_watch_session.REPORT == expected


def test_all_repo_python_files_compile() -> None:
    """Every non-vendored .py file in the repo must byte-compile."""
    import py_compile
    from pathlib import Path

    repo = Path(watch_kali.__file__).resolve().parent.parent
    offenders: list[str] = []
    for path in sorted(repo.rglob("*.py")):
        parts = set(path.relative_to(repo).parts)
        if {"vendor", ".venv", "__pycache__", ".pytest_cache"} & parts:
            continue
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            offenders.append(f"{path.as_posix()}: {exc}")
    assert not offenders, "Python files failing to compile:\n" + "\n".join(offenders)
