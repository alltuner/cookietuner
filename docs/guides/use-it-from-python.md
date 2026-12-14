---
title: Use it from Python
description: Capture a sign-in or read a browser's cookie store from Python, wait with a predicate, join chunked cookies and handle each failure.
sidebar:
  order: 6
---

## Capture a sign-in

`capture()` is the `capture` command as a function. It takes the same conditions and returns a list of `Cookie` models. All of its arguments are keyword-only.

```python
from cookietuner import capture, join_chunks

cookies = capture(
    url="https://example.com/login",
    domains={"example.com", "auth.example.com"},
    until={"sb-*-auth-token"},
    until_values=["uid!=anon_*"],
    until_url="*/dashboard*",
    settle=2,
    on_progress=lambda pending: print("waiting for", pending),
)

for cookie in cookies:
    print(cookie.domain, cookie.name, cookie.is_httponly)

token = join_chunks(cookies, "sb-abcdef-auth-token")
```

`on_progress` receives the conditions that are still outstanding whenever that list changes. `join_chunks()` puts a chunked cookie back together, because `capture()` never rewrites cookies.

## Wait with your own check

`until` also takes a predicate. cookietuner calls it on each poll with the cookies that it would return. Use it for what the options cannot express.

```python
cookies = capture(
    url="https://example.com/login",
    until=lambda cs: any(
        c.name == "uid" and not c.value.startswith("anon_") for c in cs
    ),
)
```

## Capture in an async program

`capture_async()` is the same function for an async application. `capture()` is a thin wrapper around it.

```python
from cookietuner import capture_async

cookies = await capture_async(
    url="https://example.com/login",
    domains={"example.com"},
    until={"sb-*-auth-token"},
    settle=2,
)
```

## Keep the browser with the cookies

`capture_session()` and `capture_session_async()` return a `CapturedSession`: the cookies and the identity of the browser that signed in. [Replay a session elsewhere](/docs/guides/replay-a-session/) shows how to use it.

## Handle failures

Every capture failure subclasses `CaptureError`. Each carries the exit code that the CLI uses as `exc.exit_code`. The temporary profile is deleted before any of them is raised.

```python
from cookietuner import CaptureIncomplete, CaptureTimeout, capture

try:
    cookies = capture(
        url="https://example.com/login",
        until={"session_id"},
        timeout=120,
    )
except CaptureTimeout as exc:
    print(f"gave up: {exc}")
except CaptureIncomplete as exc:
    print(f"browser closed too soon: {exc}")
```

A malformed condition raises `ValueError` before Chrome starts, so a typo costs nothing. [Python API](/docs/reference/python-api/#errors) lists every error.

## Read a browser's cookie store

The `chrome` and `safari` modules read a store, as the `cookies` command does.

```python
from cookietuner import chrome, safari

github = chrome.get_cookies(domain="github.com", profile="Profile 1")
apple = safari.get_cookies(domain="apple.com")

for profile in chrome.list_profiles():
    print(f"{profile.profile_name}: {profile.path}")
```

Chrome raises `CookieStoreUnreadable` when its cookie database exists but this process may not read it.

## Send the cookies with requests

```python
import requests

from cookietuner import chrome

cookies = chrome.get_cookies(domain="api.example.com")

session = requests.Session()
for cookie in cookies:
    session.cookies.set(
        cookie.name, cookie.value, domain=cookie.domain, path=cookie.path
    )

response = session.get("https://api.example.com/endpoint")
```
