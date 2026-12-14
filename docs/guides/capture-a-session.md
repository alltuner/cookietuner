---
title: Capture a session
description: Sign in to a site in a throwaway Chrome window and keep the cookies it sets, including session and HttpOnly cookies.
sidebar:
  order: 2
---

## Why capture

Reading the cookie store of your everyday browser has limits. Session cookies and cookies kept only in memory never reach disk. Recent macOS versions can deny access to Chrome's store. What you need is also mixed in with your whole browsing life.

`capture` avoids all three. It opens Google Chrome on a new temporary profile, with none of your history or logins, and waits while you sign in. cookietuner never types, fills or reads your credentials.

## Run a capture

Give the page to open with `--url`, the cookies to wait for with `--until`, and the output format with `-o`.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until session_id --until csrf_token -o json
```

When both cookies exist, cookietuner prints them and closes the browser. While it waits, it prints what is still missing to stderr. The line updates as each condition holds.

```text
Waiting for: session_id, csrf_token
Waiting for: csrf_token
```

Without any `--until` option, the capture ends when you close the browser. It returns every cookie set for the domains you named.

```sh
cookietuner capture --url https://example.com/login -d example.com
```

[Wait for the right cookies](/docs/guides/wait-for-the-right-cookies/) explains how to tell a signed-in session from an anonymous one.

## Capture more than one domain

`-d` repeats. Use it for a sign-in that sets cookies on several domains, such as a single sign-on hop. Each cookie keeps its own domain in the output.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com -d auth.example.com --until session_id -o json
```

Without `-d`, cookietuner returns every domain the session touched. The match is exact, as in `cookies`: name a subdomain in full. If a cookie you asked for appears on a domain you did not name, the error says so.

## Close the window early

Closing the last window, quitting Chrome with Cmd+Q and Chrome exiting on its own all mean the same thing. The capture keeps the last snapshot of the cookies that it took before the end.

If you gave conditions and that snapshot does not satisfy them, the capture fails with exit code 4 and names what was missing. It does not return a half-signed-in session. The temporary profile is deleted in every case: success, timeout, Ctrl-C or error.

## Set a time limit

`--timeout` caps the whole wait in seconds. The default is 300. When the time runs out, the capture exits with code 3.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until session_id --timeout 120
```

## Route the browser through a proxy

`--proxy` sends the browser's traffic through a proxy, so the session starts from another network. cookietuner also stops WebRTC from reaching the network directly, so it cannot expose the local address that the proxy hides.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --proxy socks5://127.0.0.1:1080
```

## Pipe the cookies into a secret store

Cookie values go to stdout. Progress and errors go to stderr. cookietuner never logs a cookie value, so the output pipes straight into a secret store.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until session_id -o json |
  my-secret-store put example-session
```

## Handle the exit codes

A script can tell failures apart by the exit code. [Command line](/docs/reference/cli/#exit-codes) lists them all.
