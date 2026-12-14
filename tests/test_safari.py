# ABOUTME: Tests for Safari cookie extraction
# ABOUTME: Verifies Safari binarycookies parsing

from pathlib import Path

import pytest
from typer.testing import CliRunner

from cookietuner import safari
from cookietuner.cli import app
from cookietuner.domain import domain_matches
from cookietuner.errors import CookieStoreUnreadable
from cookietuner.safari import get_cookies, list_profiles

runner = CliRunner()


def _skip_if_unreadable(call):
    """Runs a backend call, skipping the test where macOS denies the store."""
    try:
        return call()
    except CookieStoreUnreadable as exc:
        pytest.skip(str(exc))


def _deny_reading(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Points Safari at a cookie file that exists but whose open is denied."""
    store = tmp_path / "Cookies.binarycookies"
    store.write_bytes(b"")
    monkeypatch.setattr(safari, "_get_cookies_path", lambda: store)

    def deny(*args: object, **kwargs: object) -> None:
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr("builtins.open", deny)
    return store


def test_list_profiles_returns_safari_profile() -> None:
    """list_profiles should return Safari profile if Safari is installed."""
    profiles = list_profiles()
    assert isinstance(profiles, list)
    # Safari has at most one profile
    assert len(profiles) <= 1
    if profiles:
        assert profiles[0].browser == "safari"
        assert profiles[0].profile_name == "Default"


def test_get_cookies_returns_list() -> None:
    """get_cookies should return a list of cookies."""
    cookies = _skip_if_unreadable(get_cookies)
    assert isinstance(cookies, list)


def test_get_cookies_filters_by_domain() -> None:
    """get_cookies should filter by domain when specified."""
    cookies = _skip_if_unreadable(lambda: get_cookies(domain="apple.com"))
    for cookie in cookies:
        assert domain_matches(cookie.domain, "apple.com")


def test_get_cookies_reports_an_unreadable_cookie_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A cookie file macOS denies should be named, with the way to allow it."""
    store = _deny_reading(monkeypatch, tmp_path)

    with pytest.raises(CookieStoreUnreadable, match="Full Disk Access") as info:
        get_cookies()

    assert str(store) in str(info.value)


def test_cookies_command_reports_an_unreadable_safari_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The CLI should print the denial and exit 1, not show a traceback."""
    _deny_reading(monkeypatch, tmp_path)

    result = runner.invoke(app, ["cookies", "-b", "safari"])

    assert result.exit_code == 1
    assert "Full Disk Access" in result.output
    assert result.exception is None or isinstance(result.exception, SystemExit)
