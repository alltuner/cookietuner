---
title: Command line
description: Every cookietuner command and option, the output formats, and the exit codes a script can rely on.
sidebar:
  order: 1
---

The `cookietuner` command has the subcommands `cookies`, `capture` and `profiles`. `cookietuner --help` lists them, and `cookietuner <command> --help` lists the options of one. On a system other than macOS, every command prints an error and exits with code 1.

## `cookies`

Lists the cookies that a browser stores.

```sh
cookietuner cookies -b chrome -d github.com
```

| Option | Description |
|---|---|
| `-b`, `--browser` | The browser to read: `chrome` or `safari`. Required. |
| `-d`, `--domain` | Keep only this exact domain. A leading dot is ignored, and subdomains do not match. |
| `-p`, `--profile` | The Chrome profile to read. Safari has one profile, so it ignores this option. Default: `Default`. |
| `-o`, `--output` | The output format. See [Output formats](#output-formats). Default: `table`. |

## `capture`

Opens Chrome on a throwaway profile, waits while you sign in, and keeps the cookies. It finishes once every `--until`, `--until-value` and `--until-url` holds at the same time. Without any of them, it finishes when you close the browser.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until session_id -o json
```

| Option | Description |
|---|---|
| `--url` | The page to open for signing in. Required. |
| `-d`, `--domain` | Keep only these exact domains. A leading dot is ignored. Repeatable. |
| `--until` | A cookie name or glob to wait for. A name also matches a complete chunk set (`name.0`, `name.1` and so on). Repeatable. |
| `--until-value` | Wait for a cookie's value: `name=glob`, or `name!=glob` to wait until it stops matching. The cookie has to exist either way. Repeatable. |
| `--until-url` | Wait for an open page's URL to match this glob. With a leading `!`, wait until no page matches. |
| `--settle` | Seconds to keep polling after everything asked for is there, so late cookies and trailing chunks land. Default: `0.0`. |
| `-o`, `--output` | The output format. See [Output formats](#output-formats). Default: `table`. |
| `--identity` | Also print the browser's user agent, client hints and language. It prints only with `-o json`. Off by default. |
| `--timeout` | Seconds before giving up. Default: `300.0`. |
| `--passwords` | Load Apple's iCloud Passwords extension, to sign in from the Passwords app instead of typing. Off by default. |
| `--proxy` | A proxy for the browser, for example `socks5://127.0.0.1:1080`. |

The guides explain the options in use: [Capture a session](/docs/guides/capture-a-session/), [Wait for the right cookies](/docs/guides/wait-for-the-right-cookies/), [Sign in from the Passwords app](/docs/guides/sign-in-from-the-passwords-app/) and [Replay a session elsewhere](/docs/guides/replay-a-session/).

## `profiles`

Lists the browser profiles that cookietuner can read.

```sh
cookietuner profiles -b chrome
```

| Option | Description |
|---|---|
| `-b`, `--browser` | Show the profiles of this browser only: `chrome` or `safari`. |

## Output formats

`cookies` and `capture` take `-o`.

| Format | Shows |
|---|---|
| `table` | Domain, name, value, expiry and flags. Values over 40 characters are cut. |
| `short` | Domain, name and value. Values over 50 characters are cut. |
| `line` | One cookie per line, as `domain name value`, with the full value. |
| `json` | A list of cookie objects, with the full value. With `--identity`, one object with the cookies and the browser. |

cookietuner writes cookies to stdout and every message to stderr.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success. |
| 1 | The system is not macOS, a browser's cookie store could not be read, or a capture failed with no more specific cause. |
| 2 | An option was wrong. |
| 3 | The capture timed out. |
| 4 | The browser ended before the conditions held. |
| 5 | Google Chrome is not installed. |
| 6 | Chrome's profile folder could not be read. Only `--passwords` needs it. |
| 7 | The iCloud Passwords extension is not installed in Chrome. |
| 130 | You interrupted the capture with Ctrl-C. |
