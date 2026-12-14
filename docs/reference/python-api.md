---
title: Python API
description: Every public function, model and error of cookietuner, with arguments, types, defaults and exit codes.
sidebar:
  order: 2
---

The package exports the capture functions, `join_chunks`, the `Cookie` and `CapturedSession` models, the errors and `main`. The store readers live in the `cookietuner.chrome` and `cookietuner.safari` modules.

## `capture`

```python
from cookietuner import Cookie, capture

cookies: list[Cookie] = capture(
    url: str,
    domains: Iterable[str] | None = None,
    until: Iterable[str] | Callable[[list[Cookie]], bool] | None = None,
    until_values: Iterable[str] | None = None,
    until_url: str | None = None,
    settle: float = 0.0,
    timeout: float = 300.0,
    passwords: bool = False,
    proxy: str | None = None,
    on_progress: Callable[[list[str]], None] | None = None,
)
```

Opens Google Chrome on a throwaway profile, waits while a person signs in, and returns the cookies that session set. The profile is deleted when the capture ends, including on timeout, cancellation or error. All arguments are keyword-only.

| Argument | Type | Default | Description |
|---|---|---|---|
| `url` | `str` | required | Page to open, usually a sign-in form. |
| `domains` | `Iterable[str] \| None` | `None` | Keep only cookies for exactly these domains. A leading dot is ignored and subdomains do not match. Every domain is kept when empty. |
| `until` | `Iterable[str] \| Callable \| None` | `None` | Cookie names or globs to wait for, or a predicate. |
| `until_values` | `Iterable[str] \| None` | `None` | Value conditions, each `name=glob` or `name!=glob`. |
| `until_url` | `str \| None` | `None` | A glob that an open page's URL must match. With a leading `!`, a glob that no page may match. |
| `settle` | `float` | `0.0` | Seconds to keep polling after the conditions first hold. |
| `timeout` | `float` | `300.0` | Seconds before giving up. |
| `passwords` | `bool` | `False` | Load Apple's iCloud Passwords extension, copied from your own Chrome. Pairing is asked for on every capture. This is the only option that needs access to your Chrome profile folder. |
| `proxy` | `str \| None` | `None` | Proxy for the browser, for example `socks5://127.0.0.1:1080`. |
| `on_progress` | `Callable[[list[str]], None] \| None` | `None` | Called with the conditions still outstanding whenever that list changes. |

It returns the cookies in effect when the wait finished, exactly as the browser had them. A chunked cookie comes back in chunks, and nothing is rewritten.

### When a capture is done

A capture finishes on the first poll where every condition given holds at once. The browser is asked for its cookies and its open pages four times a second.

- **Names** (`until`) match a cookie name, a glob (`*`, `?`, `[seq]`, case-sensitive), or a complete chunk set: `name.0`, `name.1` and so on, from `.0` with no gap. Nothing in a cookie says how many chunks there will be, so a set looks complete as soon as it has `.0`. `settle` covers that. Chunks are completed only within one domain.
- **Values** (`until_values`) need the cookie to exist and its value to match, or, with `!=`, not to match. The cookie existing is part of the condition either way, so `uid!=anon_*` is not satisfied by `uid` being absent. The name side may be a glob. The split is on the first `=`, so a pattern may contain more of them.
- **URL** (`until_url`) matches any open `http` or `https` page. With a leading `!`, it waits until none of them matches. Pages such as `about:blank` and Chrome's own tabs are ignored.
- **A predicate** (`until` as a callable) is called on each poll with the cookies that would be returned.
- **`settle`** keeps polling for that many seconds after the conditions first hold, then returns the last snapshot. Once the conditions have held, the capture is done settling even if they stop holding. If `timeout` runs out or the browser ends while it settles, it returns what it has instead of failing.

With no conditions at all, the capture ends when the browser does, and `settle` does nothing.

A malformed condition raises `ValueError` before Chrome starts.

### When the browser ends

Closing the last window, quitting Chrome (Cmd+Q) and Chrome exiting on its own are the same event. The capture answers with the last snapshot it took before the end. If conditions were given and that snapshot does not satisfy them, it raises `CaptureIncomplete` instead of returning a partial session.

## `capture_async`

```python
cookies = await capture_async(url=..., ...)
```

The same function for an async application, with the same arguments. `capture` is a thin wrapper around it.

## `capture_session`

```python
from cookietuner import CapturedSession, capture_session

session: CapturedSession = capture_session(url=..., ...)
```

The same capture as `capture`, with the same arguments, conditions and errors. It returns the identity of the browser alongside the cookies. The identity is read once the window is up and before the first poll, so it comes back however the capture ends. Reading it runs one expression in the page that the capture opened, which is why this is a separate function: `capture` does not touch that page at all.

## `capture_session_async`

```python
session = await capture_session_async(url=..., ...)
```

The same function for an async application.

## `join_chunks`

```python
join_chunks(cookies: list[Cookie], name: str) -> str | None
```

Reassembles a cookie that an auth library split into `name.0`, `name.1` and so on. `capture` never rewrites cookies, so this is how you get the value back.

A cookie named exactly `name` wins over a chunk set. It returns `None` when neither a whole cookie nor a complete set is there. It raises `ValueError` when the cookies hold more than one value for `name`, which a capture over several domains can produce. Filter to one domain first.

## `main`

The console-script entry point, `cookietuner` on the command line. Calling it runs the CLI and exits the process. A library should call `capture` instead.

## `Cookie`

```python
from cookietuner import Cookie
```

A pydantic model.

| Field | Type | Description |
|---|---|---|
| `domain` | `str` | Cookie domain. |
| `name` | `str` | Cookie name. |
| `value` | `str` | Cookie value. |
| `path` | `str` | Cookie path. |
| `expires` | `datetime \| None` | Expiry time. `None` for a session cookie. |
| `is_secure` | `bool` | The Secure flag. |
| `is_httponly` | `bool` | The HttpOnly flag. |
| `same_site` | `str \| None` | The SameSite policy: `none`, `lax` or `strict`. |
| `is_expired` | `bool` | Computed: whether the cookie has expired. |

## `CapturedSession`

What `capture_session` returns: the cookies, and the browser that signed in.

| Field | Type | Description |
|---|---|---|
| `cookies` | `list[Cookie]` | Exactly what `capture` would have returned. |
| `user_agent` | `str` | The user agent string that the browser sends. |
| `client_hints` | `dict[str, str]` | `sec-ch-ua`, `sec-ch-ua-mobile` and `sec-ch-ua-platform`, as this Chrome sends them. |
| `high_entropy_hints` | `dict[str, str]` | `sec-ch-ua-full-version-list`, `sec-ch-ua-platform-version`, `sec-ch-ua-arch`, `sec-ch-ua-bitness` and `sec-ch-ua-model`. |
| `accept_language` | `str \| None` | The languages of the browser, as it renders them: `en-GB,en-US;q=0.9,en;q=0.8`. |
| `final_url` | `str \| None` | The page the capture ended on. It can carry tokens in its query string. |

`headers()` returns the headers that this browser sends without being asked: the user agent, the language and the three low-entropy `sec-ch-ua` hints. The high-entropy hints are left out, because a site receives those only when it asks for them with `Accept-CH`. Send them yourself if it does.

The hints are read from `navigator.userAgentData`, which exists only in a secure context. A sign-in page on plain `http` has none to give. Both hint dictionaries come back empty there, and `headers()` leaves them out. The user agent and the language come from the browser itself and are always there.

## Errors

`CaptureError` is the base class of every capture failure. Each error carries the exit code that the CLI reports it with, as `exc.exit_code`. Messages name cookies and conditions, never values or live URLs.

| Error | Exit code | Raised when |
|---|---|---|
| `CaptureError` | 1 | Base class. Also any capture failure with no more specific type. |
| `CaptureTimeout` | 3 | `timeout` passed before the conditions held. It names the unmet ones. |
| `CaptureIncomplete` | 4 | The browser ended before the conditions held. |
| `ChromeNotFound` | 5 | No usable Google Chrome. |
| `ProfileAccessDenied` | 6 | Chrome's profile folder could not be read, with a hint about macOS privacy settings. Only `passwords=True` needs it. |
| `PasswordsExtensionMissing` | 7 | The profile was readable, but the iCloud Passwords extension is not installed to copy from. |

Exit code 2 is left alone. The command line itself exits with 2 when an option is wrong.

`CookieStoreUnreadable` is separate and does not subclass `CaptureError`. The store readers (`chrome.get_cookies`, `chrome.list_profiles`) raise it when a browser's cookie database exists but this process may not read it.

| Error | Raised when |
|---|---|
| `CookieStoreUnreadable` | A browser's cookie store exists but cannot be read. |

## `chrome`

```python
from cookietuner import chrome
```

| Function | Returns | Description |
|---|---|---|
| `chrome.get_cookies(domain=None, profile="Default")` | `list[Cookie]` | Reads and decrypts the cookies of one Chrome profile. `domain` matches exactly. |
| `chrome.list_profiles()` | `list[BrowserProfile]` | Lists the Chrome profiles that have a cookie file. |

Both raise `CookieStoreUnreadable` when the folder or file exists but cannot be read.

## `safari`

```python
from cookietuner import safari
```

| Function | Returns | Description |
|---|---|---|
| `safari.get_cookies(domain=None, profile="Default")` | `list[Cookie]` | Reads Safari's cookie file. `profile` is ignored, because Safari has one profile. |
| `safari.list_profiles()` | `list[BrowserProfile]` | Returns the one Safari profile, or an empty list if there is no cookie file. |

A `BrowserProfile` has the fields `browser`, `profile_name` and `path`, all `str`.
