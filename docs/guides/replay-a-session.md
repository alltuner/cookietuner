---
title: Replay a session elsewhere
description: Keep the browser's user agent, client hints and language with the cookies, so a script can send the same requests the browser did.
sidebar:
  order: 5
---

## Why cookies are not enough

Sites bind a session to the browser that signed in. A request that arrives with the right cookies and a different user agent is what they look for to spot a stolen session.

`--identity` prints the browser together with the cookies. A script can then replay the session as the browser that opened it.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until session_id -o json --identity
```

## Read the output

With `--identity`, the JSON is one object instead of a list. Its `cookies` field holds the same list that you get without the option.

```json
{
  "cookies": [
    {
      "domain": "example.com",
      "name": "session_id",
      "value": "s3cr3t",
      "path": "/",
      "is_secure": true,
      "is_httponly": true,
      "is_expired": false
    }
  ],
  "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36",
  "client_hints": {
    "sec-ch-ua": "\"Google Chrome\";v=\"155\", \"Chromium\";v=\"155\", \"Not(A:Brand\";v=\"24\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"macOS\""
  },
  "high_entropy_hints": {
    "sec-ch-ua-full-version-list": "\"Google Chrome\";v=\"155.0.8059.79\", \"Chromium\";v=\"155.0.8059.79\", \"Not(A:Brand\";v=\"24.0.0.0\"",
    "sec-ch-ua-platform-version": "\"27.0.1\"",
    "sec-ch-ua-arch": "\"arm\"",
    "sec-ch-ua-bitness": "\"64\"",
    "sec-ch-ua-model": "\"\""
  },
  "accept_language": "en-GB,en-US;q=0.9,en;q=0.8",
  "final_url": "https://example.com/dashboard"
}
```

- `client_hints` holds the three low-entropy hints, which Chrome sends without being asked.
- `high_entropy_hints` holds the rest. A site receives those only when it asks for them with `Accept-CH`, so they are kept apart.
- `final_url` is the page the capture ended on.

The identity prints only as JSON. With `-o table`, `--identity` does nothing, and cookietuner says so on stderr.

:::caution[final_url can carry a token]
A sign-in redirect often puts a token in its query string or fragment. cookietuner prints the URL with the cookies on stdout, and never in a progress line or an error message.
:::

The client hints come from `navigator.userAgentData`, which a page has only in a secure context. A sign-in page on plain `http` has none to give. There the hints come back empty, and you get the user agent and the language, which come from the browser itself.

## Replay it from Python

`capture_session` returns the same data as a `CapturedSession`. Its `headers()` method gives the headers that the browser sends on its own.

```python
import requests

from cookietuner import capture_session

session = capture_session(
    url="https://example.com/login",
    domains={"example.com"},
    until={"session_id"},
)

reuse = requests.Session()
reuse.headers.update(session.headers())
for cookie in session.cookies:
    reuse.cookies.set(
        cookie.name, cookie.value, domain=cookie.domain, path=cookie.path
    )

reuse.get("https://example.com/api/me")
```

`headers()` returns the user agent, the language and the three low-entropy `sec-ch-ua` hints. See [`CapturedSession`](/docs/reference/python-api/#capturedsession).
