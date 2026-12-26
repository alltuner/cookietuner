# ABOUTME: Tests for capturing cookies from a throwaway Chrome sign-in
# ABOUTME: Drives real Chrome against a local server, so no browser state is mocked

import asyncio
import http.server
import os
import signal
import subprocess
import tempfile
from collections.abc import Awaitable, Callable, Iterator
from pathlib import Path
from typing import Any, TypeVar

import pytest

from cookietuner.capture import (
    IDENTITY_GRACE,
    POLL_INTERVAL,
    PROFILE_PREFIX,
    _BrowserGone,
    _CallRefused,
    _Chrome,
    _wait_for_cookies,
    capture,
    capture_async,
    capture_session,
    capture_session_async,
    chrome_app_path,
    chrome_arguments,
    to_cookie,
)
from cookietuner.conditions import Conditions, Progress, build, join_chunks
from cookietuner.errors import CaptureIncomplete, CaptureTimeout
from cookietuner.models import Cookie

from .conftest import KEYBOARD_TIMEOUT, serve

PAGE = b"<html><body>signed in</body></html>"
# Stands in for a person closing the window once they've signed in. The delay
# is well past one poll, so the test checks the close signal, not the race
# between a cookie being set and the window vanishing.
SELF_CLOSING_PAGE = (
    b"<html><body><script>setTimeout(window.close, 1500)</script></body></html>"
)

# A cookie too big for one header, split the way Supabase's SSR helpers do it.
CHUNKED = "sb-test-auth-token"

SIGN_IN_FORM = """<html><body>
<form id="signin" method="post" action="/signin">
  <input name="who" value="someone">
</form>
<script>
  setTimeout(() => document.getElementById("signin").submit(), 300);
</script>
</body></html>""".encode()

# The same page with nobody signing in, so what a capture sees there is settled
# rather than a race against the script above.
WAITING_TO_SIGN_IN = b"<html><body>the sign-in page, untouched</body></html>"

# The trailing chunk lands well after the sign-in conditions first hold, so only
# a capture that settles sees it. Several polls' worth, because a loaded CI
# runner is allowed to be slow without the result changing.
TRAILING_CHUNK_DELAY_MS = 2000
SETTLE_LONG_ENOUGH = 5.0
DASHBOARD_PAGE = f"""<html><body>dashboard
<script>
  setTimeout(
    () => document.cookie = "{CHUNKED}.1=second; Path=/",
    {TRAILING_CHUNK_DELAY_MS},
  );
</script>
</body></html>""".encode()


class _Handler(http.server.BaseHTTPRequestHandler):
    """Sets one HttpOnly session cookie and one persistent cookie."""

    body = PAGE

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Set-Cookie", "session_id=s3cr3t; Path=/; HttpOnly")
        self.send_header("Set-Cookie", "csrf_token=tok3n; Path=/; Max-Age=3600")
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(self.body)

    def log_message(self, format: str, *args: object) -> None:
        pass


class _SelfClosingHandler(_Handler):
    body = SELF_CLOSING_PAGE


# A page that doesn't want to be identified. Sign-in pages do replace what is
# on the navigator, and asking this one anything raises instead of answering.
# It marks the window once it has, so a test can tell the refusal is in place.
HOSTILE_PAGE = b"""<html><body>sign in
<script>
  Object.defineProperty(navigator, "userAgentData", {
    get() {
      throw new Error("not telling");
    },
  });
  window.refused = true;
</script>
</body></html>"""


class _HostileHandler(_Handler):
    body = HOSTILE_PAGE


class _RecordingHandler(_Handler):
    """Keeps the headers each request arrived with, as the browser sent them."""

    received: list[dict[str, str]] = []

    def do_GET(self) -> None:
        type(self).received.append(
            {name.lower(): value for name, value in self.headers.items()}
        )
        super().do_GET()


class _SignInHandler(_Handler):
    """A sign-in in the shape real ones come in.

    The name that means "signed in" is set for anonymous visitors too, the real
    session arrives only after a form post, its token is split across chunks,
    and the last chunk turns up after the redirect to the dashboard.
    """

    login_page = SIGN_IN_FORM

    def do_GET(self) -> None:
        if self.path.startswith("/dashboard"):
            self._page(DASHBOARD_PAGE)
        elif self.path in ("/", "/login"):
            # Deliberately the same name the signed-in session uses, so a
            # capture waiting on the name alone would finish here.
            self._page(self.login_page, ["uid=anon_7; Path=/"])
        else:
            # Anything else, Chrome's favicon request included, must not reset
            # the cookies this sign-in is about.
            self.send_error(404)

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.send_response(303)
        self.send_header("Location", "/dashboard")
        for cookie in (
            "uid=real_42; Path=/",
            "session_id=s3cr3t; Path=/; HttpOnly",
            f"{CHUNKED}.0=first; Path=/",
        ):
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _page(self, body: bytes, cookies: tuple[str, ...] | list[str] = ()) -> None:
        self.send_response(200)
        for cookie in cookies:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class _WaitingToSignInHandler(_SignInHandler):
    """The same sign-in, with nobody signing in on it.

    Only the anonymous cookie is ever set, so what a capture finds here is a
    fact rather than a race against a script submitting the form.
    """

    login_page = WAITING_TO_SIGN_IN


@pytest.fixture
def login_url() -> Iterator[str]:
    """Serves a page that sets cookies, on a loopback port."""
    yield from serve(_Handler)


@pytest.fixture
def self_closing_url() -> Iterator[str]:
    """Serves a page whose script closes the window shortly after load."""
    yield from serve(_SelfClosingHandler)


@pytest.fixture
def hostile_url() -> Iterator[str]:
    """Serves a page that raises when the identity is read from it."""
    yield from serve(_HostileHandler)


@pytest.fixture
def recording_url() -> Iterator[str]:
    """Serves the same page, keeping the headers the browser asked with."""
    _RecordingHandler.received = []
    yield from serve(_RecordingHandler)


@pytest.fixture
def sign_in_url() -> Iterator[str]:
    """Serves the anonymous-then-real sign-in, with chunks and a redirect."""
    yield from serve(_SignInHandler)


@pytest.fixture
def waiting_to_sign_in_url() -> Iterator[str]:
    """Serves the same sign-in page, with nobody signing in on it."""
    yield from serve(_WaitingToSignInHandler)


def _leftover_profiles() -> list[Path]:
    return list(Path(tempfile.gettempdir()).glob(f"{PROFILE_PREFIX}*"))


@pytest.fixture
def no_leftover_profiles() -> Iterator[None]:
    """Fails the test if a capture leaves its temporary profile behind."""
    before = set(_leftover_profiles())
    yield
    assert set(_leftover_profiles()) - before == set()


_requires_chrome = pytest.mark.skipif(
    chrome_app_path() is None, reason="Google Chrome is not installed"
)


def drives_chrome(test: Callable[..., None]) -> Callable[..., None]:
    """Marks a test that opens a real Chrome window.

    Deselect these with ``-m "not browser"`` where no desktop session exists.
    """
    return pytest.mark.browser(_requires_chrome(test))


def test_to_cookie_treats_a_session_cookie_as_never_expiring() -> None:
    cookie = to_cookie(
        {
            "name": "session_id",
            "value": "s3cr3t",
            "domain": "example.com",
            "path": "/",
            "expires": -1,
            "httpOnly": True,
            "secure": True,
            "session": True,
        }
    )
    assert cookie.expires is None
    assert cookie.is_httponly is True
    assert cookie.is_secure is True
    assert cookie.same_site is None


def test_to_cookie_reads_expiry_and_samesite() -> None:
    cookie = to_cookie(
        {
            "name": "csrf_token",
            "value": "tok3n",
            "domain": ".example.com",
            "path": "/app",
            "expires": 1_792_021_080,
            "httpOnly": False,
            "secure": False,
            "session": False,
            "sameSite": "Lax",
        }
    )
    assert cookie.expires is not None
    assert cookie.expires.year == 2026
    assert cookie.same_site == "lax"
    assert cookie.path == "/app"
    assert cookie.domain == ".example.com"


def raw_cookie(name: str, value: str = "v") -> dict[str, Any]:
    return {
        "name": name,
        "value": value,
        "domain": "example.com",
        "path": "/",
        "expires": -1,
        "session": True,
    }


class _FakeBrowser:
    """Hands out scripted polls, then tears the session down.

    Only the DevTools transport is stood in for; the waiting, settling and
    browser-end logic under test is the real thing. Killing real Chrome covers
    that path too, but not deterministically enough to pin this behaviour on.
    """

    def __init__(
        self,
        polls: list[list[dict[str, Any]]],
        *,
        ends_after: int | None = None,
        closes_after: int | None = None,
        urls: list[str] | None = None,
    ) -> None:
        """Polls are served in order, the last one standing in for no change.

        ``ends_after`` is the poll the DevTools session dies on, as it does
        when Chrome quits. ``closes_after`` leaves Chrome running with no page
        left, as closing the last window does. ``urls`` is what its open pages
        are showing.
        """
        self._polls = polls
        self._ends_after = ends_after
        self._closes_after = closes_after
        self._urls = ["https://example.com/login"] if urls is None else urls
        self._taken = 0

    async def cookies(self) -> list[dict[str, Any]]:
        self._taken += 1
        if self._ends_after is not None and self._taken > self._ends_after:
            raise _BrowserGone("Chrome closed the DevTools pipe")
        return self._polls[min(self._taken, len(self._polls)) - 1]

    async def pages(self) -> list[str]:
        if self._closes_after is not None and self._taken > self._closes_after:
            return []
        return self._urls


def wait_on(
    browser: _FakeBrowser,
    conditions: Conditions,
    settle: float = 0.0,
    on_progress: Callable[[list[str]], None] | None = None,
    progress: Progress | None = None,
) -> list[Cookie]:
    progress = progress or Progress(pending=conditions.describe())
    return asyncio.run(
        _wait_for_cookies(
            browser,  # type: ignore[arg-type]
            frozenset(),
            conditions,
            settle,
            on_progress,
            progress,
        )
    )


def test_a_browser_that_vanishes_mid_poll_answers_with_the_last_snapshot() -> None:
    """Quitting Chrome tears down the session the cookies are read from.

    The read for that poll fails, so the snapshot before it is the answer.
    Returning nothing instead would silently lose the whole sign-in.
    """
    browser = _FakeBrowser([[raw_cookie("session_id", "s3cr3t")]], ends_after=2)

    cookies = wait_on(browser, Conditions())

    assert [(c.name, c.value) for c in cookies] == [("session_id", "s3cr3t")]


def test_a_closed_window_answers_with_the_last_snapshot() -> None:
    """Closing the last window ends a capture that was given no conditions."""
    browser = _FakeBrowser([[raw_cookie("session_id")]], closes_after=1)

    cookies = wait_on(browser, Conditions())

    assert [c.name for c in cookies] == ["session_id"]


def test_a_teardown_that_reads_as_no_cookies_keeps_the_last_snapshot() -> None:
    """Closing the last window makes Chrome tear the cookie store down.

    If that reads back as an empty list rather than an error, taking it would
    throw away the sign-in on the very poll that ends the capture.
    """
    browser = _FakeBrowser([[raw_cookie("session_id")], []], closes_after=1)

    cookies = wait_on(browser, Conditions())

    assert [c.name for c in cookies] == ["session_id"]


def test_a_browser_that_ends_before_the_conditions_hold_is_incomplete() -> None:
    conditions = build(until={"session_id"}, until_values=None, until_url=None)

    with pytest.raises(CaptureIncomplete) as caught:
        wait_on(_FakeBrowser([[raw_cookie("other")]], ends_after=2), conditions)

    assert "session_id" in str(caught.value)


def test_a_closed_window_before_the_conditions_hold_is_incomplete() -> None:
    """A partial session must never come back as if it were the real thing."""
    conditions = build(until={"session_id"}, until_values=None, until_url=None)

    with pytest.raises(CaptureIncomplete):
        wait_on(_FakeBrowser([[raw_cookie("other")]], closes_after=1), conditions)


def test_a_browser_that_ends_while_settling_keeps_what_it_had() -> None:
    """The conditions did hold, so the sign-in is done however the browser ends."""
    browser = _FakeBrowser([[raw_cookie("session_id")]], ends_after=2)
    conditions = build(until={"session_id"}, until_values=None, until_url=None)

    cookies = wait_on(browser, conditions, settle=30)

    assert [c.name for c in cookies] == ["session_id"]


def test_settling_waits_for_a_cookie_that_arrives_late() -> None:
    first = [raw_cookie("auth-token.0", "first")]
    both = [raw_cookie("auth-token.0", "first"), raw_cookie("auth-token.1", "second")]
    conditions = build(until={"auth-token"}, until_values=None, until_url=None)

    without_settling = wait_on(_FakeBrowser([first, both]), conditions)
    settled = wait_on(_FakeBrowser([first, both]), conditions, settle=0.6)

    assert [c.name for c in without_settling] == ["auth-token.0"]
    assert join_chunks(settled, "auth-token") == "firstsecond"


def test_progress_opens_with_the_full_list_then_reports_changes() -> None:
    """Someone watching has to be told what the capture is waiting for.

    The first report comes before any poll, and after that only a change is
    worth a line.
    """
    reported: list[list[str]] = []
    browser = _FakeBrowser(
        [[raw_cookie("other")], [raw_cookie("other")], [raw_cookie("session_id")]]
    )
    conditions = build(until={"session_id"}, until_values=None, until_url=None)

    wait_on(browser, conditions, on_progress=reported.append)

    assert reported == [["session_id"], []]


def test_progress_says_nothing_when_there_is_nothing_to_wait_for() -> None:
    """With no conditions there is no progress to report, only a closed browser."""
    reported: list[list[str]] = []
    browser = _FakeBrowser([[raw_cookie("session_id")]], closes_after=1)

    wait_on(browser, Conditions(), on_progress=reported.append)

    assert reported == []


def test_the_page_the_sign_in_ended_on_is_kept() -> None:
    """Closing the window leaves no page, so the poll before it is the answer."""
    progress = Progress()

    wait_on(
        _FakeBrowser([[raw_cookie("session_id")]], closes_after=1),
        Conditions(),
        progress=progress,
    )

    assert progress.final_url == "https://example.com/login"


def test_a_blank_page_is_not_where_a_sign_in_ended() -> None:
    """Chrome's own blank tabs come and go, so they are not a destination."""
    progress = Progress()

    wait_on(
        _FakeBrowser(
            [[raw_cookie("session_id")]], closes_after=1, urls=["about:blank"]
        ),
        Conditions(),
        progress=progress,
    )

    assert progress.final_url is None


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_returns_the_cookies_it_was_told_to_wait_for(login_url: str) -> None:
    """Capture should see HttpOnly and session cookies a store reader can't."""
    cookies = capture(
        url=login_url,
        domains={"127.0.0.1"},
        until={"session_id", "csrf_token"},
        timeout=60,
    )

    by_name = {c.name: c for c in cookies}
    assert by_name.keys() >= {"session_id", "csrf_token"}
    assert by_name["session_id"].value == "s3cr3t"
    assert by_name["session_id"].is_httponly is True
    assert by_name["session_id"].expires is None
    assert by_name["csrf_token"].value == "tok3n"
    assert by_name["csrf_token"].expires is not None


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_only_returns_the_requested_domain(login_url: str) -> None:
    cookies = capture(
        url=login_url, domains={"127.0.0.1"}, until={"session_id"}, timeout=60
    )
    assert cookies
    assert {c.domain for c in cookies} == {"127.0.0.1"}


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_times_out_naming_the_cookies_that_never_arrived(
    login_url: str,
) -> None:
    with pytest.raises(CaptureTimeout) as caught:
        capture(url=login_url, domains={"127.0.0.1"}, until={"never_set"}, timeout=8)

    message = str(caught.value)
    assert "never_set" in message
    assert "s3cr3t" not in message


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_names_the_domain_a_wanted_cookie_turned_up_on(
    login_url: str,
) -> None:
    """Exact domain matching is the likeliest reason for a fruitless wait."""
    with pytest.raises(CaptureTimeout) as caught:
        capture(url=login_url, domains={"localhost"}, until={"session_id"}, timeout=8)

    message = str(caught.value)
    assert "127.0.0.1" in message
    assert "s3cr3t" not in message


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_returns_everything_for_the_domain_when_the_window_closes(
    self_closing_url: str,
) -> None:
    """Without conditions, closing the window is the signal that sign-in is done."""
    cookies = capture(url=self_closing_url, domains={"127.0.0.1"}, timeout=60)
    assert {c.name for c in cookies} == {"session_id", "csrf_token"}


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_reports_a_window_closed_before_the_cookies_appeared(
    self_closing_url: str,
) -> None:
    with pytest.raises(CaptureIncomplete) as caught:
        capture(
            url=self_closing_url, domains={"127.0.0.1"}, until={"never_set"}, timeout=60
        )

    assert "never_set" in str(caught.value)


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_waits_out_an_anonymous_session_and_collects_the_real_one(
    sign_in_url: str,
) -> None:
    """The whole point, against a sign-in shaped like the awkward real ones.

    The name is set for anonymous visitors, so only the value condition can
    tell the sign-in happened; the token is chunked; and the last chunk lands
    after the redirect, so only a settling capture sees it.
    """
    cookies = capture(
        url=sign_in_url,
        domains={"127.0.0.1"},
        until={CHUNKED},
        until_values=["uid!=anon_*"],
        until_url="*/dashboard*",
        settle=SETTLE_LONG_ENOUGH,
        timeout=60,
    )

    by_name = {c.name: c for c in cookies}
    assert by_name["uid"].value == "real_42"
    assert by_name["session_id"].is_httponly is True
    assert join_chunks(cookies, CHUNKED) == "firstsecond"


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_capture_without_settling_can_miss_the_trailing_chunk(
    sign_in_url: str,
) -> None:
    """Why --settle exists: a chunk set looks complete as soon as it has .0."""
    cookies = capture(
        url=sign_in_url,
        domains={"127.0.0.1"},
        until={CHUNKED},
        until_values=["uid!=anon_*"],
        until_url="*/dashboard*",
        timeout=60,
    )

    assert {c.name for c in cookies} >= {"uid", f"{CHUNKED}.0"}
    assert f"{CHUNKED}.1" not in {c.name for c in cookies}


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_a_name_only_condition_ends_before_anyone_signs_in(
    waiting_to_sign_in_url: str,
) -> None:
    """The problem the value condition solves, pinned down.

    The sign-in page sets the session cookie's name for anonymous visitors, so
    waiting on the name alone finishes as that page loads, with nobody signed
    in and no real session anywhere.
    """
    cookies = capture(
        url=waiting_to_sign_in_url,
        domains={"127.0.0.1"},
        until={"uid"},
        timeout=60,
    )

    by_name = {c.name: c.value for c in cookies}
    assert by_name["uid"] == "anon_7"
    assert "session_id" not in by_name


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_a_captured_session_carries_the_headers_the_site_received(
    recording_url: str,
) -> None:
    """The whole point: the identity has to be the one that signed in.

    Compared against the request the local site actually got, so a hint built
    the wrong way shows up here rather than on someone else's server.
    """
    session = capture_session(
        url=recording_url, domains={"127.0.0.1"}, until={"session_id"}, timeout=60
    )

    received = _RecordingHandler.received[0]
    sent = {name.lower(): value for name, value in session.headers().items()}
    assert session.user_agent == received["user-agent"]
    assert sent.items() <= received.items()
    assert sent.keys() >= {"user-agent", "accept-language", "sec-ch-ua"}
    assert session.high_entropy_hints["sec-ch-ua-platform-version"]
    assert session.final_url is not None
    assert session.final_url.startswith(recording_url)
    assert {c.name for c in session.cookies} >= {"session_id", "csrf_token"}


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_a_session_captured_until_the_window_closed_knows_the_browser(
    self_closing_url: str,
) -> None:
    """The identity is read up front, so closing the window can't lose it."""
    session = capture_session(url=self_closing_url, domains={"127.0.0.1"}, timeout=60)

    assert session.user_agent
    assert session.client_hints
    assert {c.name for c in session.cookies} == {"session_id", "csrf_token"}


def _capture_chrome_pid() -> int | None:
    """The browser process of a running capture, not one of its helpers.

    Matched on the temporary profile's name, so an everyday Chrome and any
    other capture are left alone.
    """
    found = subprocess.run(
        ["pgrep", "-f", PROFILE_PREFIX], capture_output=True, text=True
    )
    for pid in found.stdout.split():
        command = subprocess.run(
            ["ps", "-o", "command=", "-p", pid], capture_output=True, text=True
        ).stdout
        if PROFILE_PREFIX in command and "--type=" not in command:
            return int(pid)
    return None


_Captured = TypeVar("_Captured")


async def _capture_until_signalled(
    url: str,
    how: signal.Signals,
    capturing: Callable[..., Awaitable[_Captured]],
    **kwargs: Any,
) -> _Captured:
    """Signals the capture's own Chrome once it has what it was waiting for.

    Stands in for Cmd+Q (SIGTERM) and for Chrome dying outright (SIGKILL),
    neither of which closes a window first.
    """
    ready = asyncio.Event()

    def watch(pending: list[str]) -> None:
        if not pending:
            ready.set()

    async def end_the_browser() -> None:
        await ready.wait()
        pid = _capture_chrome_pid()
        assert pid is not None, "no capture Chrome to signal"
        os.kill(pid, how)

    ender = asyncio.create_task(end_the_browser())
    try:
        return await capturing(url=url, on_progress=watch, **kwargs)
    finally:
        ender.cancel()


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
@pytest.mark.parametrize("how", [signal.SIGTERM, signal.SIGKILL])
def test_a_browser_ended_without_closing_keeps_the_sign_in(
    login_url: str, how: signal.Signals
) -> None:
    """Quitting Chrome has to mean what closing its window means.

    A long settle keeps the capture running until the signal lands, so the
    answer can only have come from the snapshot taken before Chrome went.
    """
    cookies = asyncio.run(
        _capture_until_signalled(
            login_url,
            how,
            capture_async,
            domains={"127.0.0.1"},
            until={"session_id"},
            settle=30,
            timeout=60,
        )
    )

    assert {c.name: c.value for c in cookies}["session_id"] == "s3cr3t"


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_a_session_captured_until_chrome_quit_knows_the_browser(
    login_url: str,
) -> None:
    """Quitting Chrome outright is the last end path the identity has to survive."""
    session = asyncio.run(
        _capture_until_signalled(
            login_url,
            signal.SIGTERM,
            capture_session_async,
            domains={"127.0.0.1"},
            until={"session_id"},
            settle=30,
            timeout=60,
        )
    )

    assert session.user_agent
    assert session.client_hints
    assert {c.name: c.value for c in session.cookies}["session_id"] == "s3cr3t"


@pytest.mark.browser
def test_chrome_app_path_is_the_installed_browser() -> None:
    path = chrome_app_path()
    if path is None:
        pytest.skip("Google Chrome is not installed")
    assert path.exists()
    assert path.name == "Google Chrome"


def test_proxy_adds_the_webrtc_guard_to_the_command_line() -> None:
    """A proxied session shouldn't leak the local address over WebRTC."""
    args = chrome_arguments(
        chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        profile=Path("/tmp/profile"),
        url="https://example.com/login",
        proxy="socks5://127.0.0.1:1080",
    )
    assert "--proxy-server=socks5://127.0.0.1:1080" in args
    assert "--force-webrtc-ip-handling-policy=disable_non_proxied_udp" in args


def test_without_a_proxy_no_proxy_switches_are_passed() -> None:
    args = chrome_arguments(
        chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        profile=Path("/tmp/profile"),
        url="https://example.com/login",
        proxy=None,
    )
    assert not [a for a in args if "proxy" in a or "webrtc" in a]


def test_the_browser_is_not_flagged_as_automated() -> None:
    """Sites should see an ordinary browser, so the sign-in isn't blocked."""
    args = chrome_arguments(
        chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        profile=Path("/tmp/profile"),
        url="https://example.com/login",
        proxy=None,
    )
    assert "--disable-blink-features=AutomationControlled" in args
    assert "--enable-automation" not in args


def test_no_unsupported_flag_warning_covers_the_sign_in_page() -> None:
    """Chrome bars the blink flag as unsupported; the warning must not show."""
    args = chrome_arguments(
        chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        profile=Path("/tmp/profile"),
        url="https://example.com/login",
        proxy=None,
    )
    assert "--test-type" in args


def test_the_url_is_the_last_argument() -> None:
    """Chrome takes it positionally, so any switch has to go in front of it."""
    args = chrome_arguments(
        chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        profile=Path("/tmp/profile"),
        url="https://example.com/login",
        proxy=None,
    )

    assert args[-1] == "https://example.com/login"


def test_the_browser_a_capture_opens_has_a_window() -> None:
    """Someone has to sign in to it, so it is never launched headless."""
    args = chrome_arguments(
        chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        profile=Path("/tmp/profile"),
        url="https://example.com/login",
        proxy=None,
    )

    assert not [a for a in args if "headless" in a]


def test_every_way_in_takes_the_same_arguments() -> None:
    """Four entry points over one implementation, so a new option reaches all."""
    import inspect

    options = inspect.signature(capture_async).parameters
    for entry in (capture, capture_session, capture_session_async):
        assert inspect.signature(entry).parameters == options, entry.__name__


def test_a_malformed_condition_is_refused_before_chrome_starts() -> None:
    """Checked up front, so a typo doesn't cost a sign-in."""
    with pytest.raises(ValueError, match="name=pattern"):
        capture(url="https://example.com/login", until_values=["nonsense"])

    with pytest.raises(ValueError, match="until takes a set"):
        capture(url="https://example.com/login", until="session_id")


@pytest.mark.usefixtures("no_leftover_profiles")
@drives_chrome
def test_the_window_gives_the_sign_in_page_the_keyboard(keyboard_url: str) -> None:
    """A window someone can't type into can't be signed in on.

    Chrome leaves the keyboard in the address bar on a window that opens
    empty, so the capture has to open on the sign-in page itself.
    """
    cookies = capture(
        url=keyboard_url,
        until=["keyboard"],
        until_values=["keyboard=page"],
        timeout=KEYBOARD_TIMEOUT,
    )
    assert [c.value for c in cookies if c.name == "keyboard"] == ["page"]


@pytest.mark.usefixtures("no_leftover_profiles")
@drives_chrome
def test_a_reload_leaves_the_keyboard_on_the_page(keyboard_url: str) -> None:
    """Reloading is how a just-loaded extension reaches the sign-in page.

    Driving the browser directly, because the reload only happens on the
    --passwords path and that needs an extension no CI runner has.
    """

    async def keyboard_after_reload() -> str | None:
        chrome = chrome_app_path()
        assert chrome is not None
        profile = Path(tempfile.mkdtemp(prefix=PROFILE_PREFIX))
        browser = _Chrome(chrome, profile, keyboard_url, None)
        try:
            await browser.start()
            async with asyncio.timeout(KEYBOARD_TIMEOUT):
                while not await browser.pages():
                    await asyncio.sleep(0.1)
                await browser.reload()
                while True:
                    for raw in await browser.cookies():
                        if raw["name"] == "keyboard":
                            return str(raw["value"])
                    await asyncio.sleep(0.25)
        finally:
            await browser.stop()

    assert asyncio.run(keyboard_after_reload()) == "page"


@pytest.mark.usefixtures("no_leftover_profiles")
@drives_chrome
def test_reading_the_identity_leaves_the_keyboard_on_the_page(
    keyboard_url: str,
) -> None:
    """The identity is read by running JS in the page someone types into.

    Attaching to that page must not take the keyboard off it, or the capture
    has bought an identity at the cost of the sign-in.
    """
    session = capture_session(
        url=keyboard_url,
        until=["keyboard"],
        until_values=["keyboard=page"],
        timeout=KEYBOARD_TIMEOUT,
    )

    assert [c.value for c in session.cookies if c.name == "keyboard"] == ["page"]
    assert session.client_hints


# Well under IDENTITY_GRACE, so a page that is never going to answer failing to
# say so fails this test rather than holding the capture up.
ANSWERED_PROMPTLY = IDENTITY_GRACE / 2


@drives_chrome
@pytest.mark.usefixtures("no_leftover_profiles")
def test_a_page_that_refuses_to_be_asked_costs_the_capture_nothing(
    hostile_url: str,
) -> None:
    """An expression that throws is a call that succeeded, with no error to see.

    Read wrong, that either breaks the capture or waits out the grace period
    for an answer the page has already refused to give.
    """

    async def has_refused(browser: _Chrome) -> bool:
        session = await browser._page_session()
        if session is None:
            return False
        try:
            probe = await browser._evaluate(
                session, "({refused: window.refused === true})"
            )
        except _CallRefused:
            return False
        return probe is not None and bool(probe["refused"])

    async def identity_of(url: str) -> dict[str, Any]:
        chrome = chrome_app_path()
        assert chrome is not None
        browser = _Chrome(
            chrome, Path(tempfile.mkdtemp(prefix=PROFILE_PREFIX)), url, None
        )
        try:
            await browser.start()
            # The document commits before its script runs, and a read in
            # between gets the real identity, so the page has to have refused
            # before it is asked.
            async with asyncio.timeout(IDENTITY_GRACE):
                while not await has_refused(browser):
                    await asyncio.sleep(POLL_INTERVAL)
            async with asyncio.timeout(ANSWERED_PROMPTLY):
                return await browser.page_identity()
        finally:
            await browser.stop()

    assert asyncio.run(identity_of(hostile_url)) == {}
