<!-- ABOUTME: How to build, test and document cookietuner, and how to send a change. -->
<!-- ABOUTME: Adds the cookietuner specifics to the All Tuner Labs default contributing guide. -->

# Contributing

Thanks for taking the time to help. This guide covers cookietuner. It adds to the
[All Tuner Labs default](https://github.com/alltuner/.github/blob/main/CONTRIBUTING.md).

For a small fix (a typo, a clear bug, a docs correction), open a PR directly. For anything bigger, open an issue first so we can agree on the approach.

## Set up

cookietuner only runs on macOS. From a clone of the repo, install the dependencies and run the CLI:

```sh
git clone https://github.com/alltuner/cookietuner.git
cd cookietuner
uv sync
uv run cookietuner --help
```

## Test

Run the whole suite with:

```sh
uv run pytest
```

Tests marked `browser` drive a real Chrome. On a desktop they run headless, so the suite does not take your focus. CI runs them with a real window, which is what a capture opens. Set `COOKIETUNER_TEST_HEADLESS=0` to watch one, or skip them where there is no desktop session:

```sh
COOKIETUNER_TEST_HEADLESS=0 uv run pytest -m browser
uv run pytest -m "not browser"
```

## Lint

The pre-commit hooks run `ruff` and `ruff-format`. To run them yourself:

```sh
uv run ruff check
uv run ruff format --check
```

## Documentation

The site at [cookietuner.alltuner.com](https://cookietuner.alltuner.com/) is built from `docs/` with the All Tuner docs kit. `just site` builds it into `site/`. `just serve` serves it with live reload. Both need [Bun](https://bun.sh).

`tests/test_docs.py` fails when a command option or a public name has no entry in `docs/reference/cli.md` or `docs/reference/python-api.md`. Document every new option and name in the same PR.

Commit messages and PR titles follow [Conventional Commits](https://www.conventionalcommits.org/). release-please writes the changelog from them.
