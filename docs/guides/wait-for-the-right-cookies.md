---
title: Wait for the right cookies
description: Tell cookietuner when a sign-in is done, by cookie name, cookie value, page URL or your own check.
sidebar:
  order: 3
---

## How a capture finishes

A capture finishes on the first poll where every condition you gave holds at the same time. cookietuner asks the browser for its cookies and its open pages four times a second. Without any condition, it ends when you close the browser.

## Wait for a cookie name or a glob

`--until` takes a cookie name and can repeat. It also takes a glob, for names that a site makes per project or per tenant.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until 'sb-*-auth-token'
```

Quote the glob, or the shell tries to expand it. The wildcards are `*`, `?` and `[seq]`. Matching is case-sensitive.

## Wait for a cookie value

Many sites set their session cookie for anonymous visitors too, with a different value. If you wait for the name alone, the capture ends as the sign-in page loads, before you sign in. `--until-value` waits for the value instead.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until-value 'uid!=anon_*'
```

- `name=glob` waits until the cookie exists and its value matches.
- `name!=glob` waits until the cookie exists and its value stops matching.

The cookie has to exist either way, so a cookie that is absent never satisfies `name!=glob`.

## Wait for a page URL

`--until-url` waits for an open page whose URL matches a glob. It is often the clearest sign that the sign-in is done.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until-url '*/dashboard*'
```

With a leading `!`, it waits until no open page matches. Use it when the sign-in redirects to a page you cannot predict.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until-url '!*/login*'
```

Only `http` and `https` pages count. Pages such as `about:blank` and Chrome's own tabs are ignored.

:::note[cookietuner never prints a page URL while it waits]
A sign-in redirect can carry tokens in its query string or fragment. Progress lines and error messages name the pattern you gave, never the page the browser is on.
:::

## Wait for chunked cookies

Some auth libraries split a cookie that is too big for one header into `name.0`, `name.1` and so on. Supabase's SSR helpers do this above about 4 KB. `--until name` matches a complete set of chunks as well as a plain cookie, so you ask for the name you know.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until 'sb-*-auth-token' --settle 2 -o json
```

Nothing in a cookie says how many chunks there will be. A set counts as complete as soon as it has `.0`. `--settle` covers the gap: it keeps polling for the seconds you give after everything holds, so a trailing chunk still arrives.

cookietuner returns the cookies exactly as the browser had them, in chunks. [`join_chunks`](/docs/reference/python-api/#join_chunks) puts the value back together.

## Settle after the conditions hold

`--settle 2` keeps polling for 2 more seconds once every condition holds. Late cookies, trailing chunks and redirects after the sign-in land in that window. If the timeout runs out or the browser ends while it settles, the capture returns what it has instead of failing.

`--settle` does nothing without `--until`, `--until-value` or `--until-url`, and cookietuner says so.

## Combine conditions

Every condition has to hold at the same time.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com -d auth.example.com \
  --until session_id --until 'sb-*-auth-token' \
  --until-value 'uid!=anon_*' \
  --until-url '*/dashboard*' \
  --settle 2 -o json
```

For a check that the options cannot express, pass a predicate from [Python](/docs/guides/use-it-from-python/).
