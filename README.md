<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://brand.alltuner.com/logos/cookietuner/carved/horizontal-on-dark-plate.svg">
    <img src="https://brand.alltuner.com/logos/cookietuner/carved/horizontal.svg" alt="cookietuner">
  </picture>
</p>

cookietuner reads and captures cookies from the browsers on your Mac. It decrypts Chrome's cookie database with the key in your Keychain and parses Safari's binary cookie file. When a store cannot give you what you need, `cookietuner capture` opens Chrome on a throwaway profile, waits while you sign in, and keeps the cookies that session set. It is for scripts and agents that need a signed-in session, and it runs only on macOS.

## Install

```sh
uv tool install cookietuner
```

## Example

```sh
cookietuner cookies -b safari -d github.com
```

## Learn more

- [cookietuner.alltuner.com](https://cookietuner.alltuner.com/): the project site.
- [Getting started](https://cookietuner.alltuner.com/docs/getting-started/): install it and run your first command.
- [Read browser cookies](https://cookietuner.alltuner.com/docs/guides/read-browser-cookies/): browsers, profiles, domains and output formats.
- [Capture a session](https://cookietuner.alltuner.com/docs/guides/capture-a-session/): sign in once and keep the cookies.
- [Command line](https://cookietuner.alltuner.com/docs/reference/cli/) and [Python API](https://cookietuner.alltuner.com/docs/reference/python-api/): every option and name.
- [Changelog](https://cookietuner.alltuner.com/docs/changelog/)
- [Contributing](https://github.com/alltuner/cookietuner/blob/main/CONTRIBUTING.md)
- [License](https://github.com/alltuner/cookietuner/blob/main/LICENSE): MIT.
- [Sponsor the project](https://alltuner.com/sponsor/)

cookietuner is an open source project by [All Tuner Labs](https://www.alltuner.com/).
