---
title: Sign in from the Passwords app
description: Load Apple's iCloud Passwords extension into the capture window, so you sign in with saved passwords, codes and passkeys.
sidebar:
  order: 4
---

## Load the extension

`--passwords` loads Apple's iCloud Passwords extension into the temporary profile. You then sign in from the Passwords app (saved passwords, verification codes, passkeys) instead of typing.

```sh
cookietuner capture --url https://example.com/login \
  -d example.com --until session_id --passwords
```

cookietuner copies the extension from the one already installed in your own Chrome, so install it there first. The extension's native helper talks only to the extension's Chrome Web Store identity. The copy keeps that identity.

:::note[Pairing happens every time]
The profile is new on every capture, so the extension asks to pair with the Passwords app on each run. That is the cost of leaving nothing behind.
:::

## Access to Chrome's folder

`--passwords` is the only option that reads your Chrome profile folder, to copy the extension out of it. macOS restricts that folder. When cookietuner can't read it, the capture fails with this error and exit code 6:

```text
Error: Chrome's profile folder is unreadable: ...
```

On macOS 27 the folder is restricted to Chrome itself, and Full Disk Access does not lift it. `--passwords` can't load the extension there: drop the flag and sign in by typing. A capture without `--passwords` needs no access to the folder.

On earlier macOS versions, open System Settings, then Privacy & Security, then Full Disk Access. Grant it to the terminal or app that runs cookietuner, and try again.

If the extension is not installed in Chrome, the capture fails with exit code 7. Full Disk Access does not help with that one: install the extension.

Capturing without `--passwords` needs no access to the folder at all. If you only need the cookies, drop the flag.
