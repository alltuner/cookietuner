---
tagline: Read browser cookies on macOS, or capture a fresh sign-in.
install:
  - label: uv
    command: uv tool install cookietuner
  - label: From source
    command: git clone https://github.com/alltuner/cookietuner.git && cd cookietuner && uv sync
install_note: Or run it once with `uvx cookietuner cookies -b safari`.
usage:
  lang: sh
  code: |
    cookietuner cookies -b chrome -d github.com
  caption: Print the cookies that Chrome stores for github.com.
demo:
  - label: Read
    terminal: |
      # One cookie per line: domain, name, value
      $ cookietuner cookies -b safari -d example.com -o line
      example.com theme dark
      example.com session_id s3cr3t
    caption: Read Safari's cookies for one domain, in the format a shell loop reads.
  - label: Capture
    terminal: |
      # Chrome opens on a throwaway profile. You sign in there.
      $ cookietuner capture --url https://example.com/login \
          -d example.com --until session_id -o line
      Opening Chrome on a throwaway profile. Sign in there.
      Waiting for: session_id
      Everything asked for is there.
      example.com session_id s3cr3t
    caption: Sign in once. cookietuner keeps the cookies and deletes the profile.
facts:
  - MIT license
  - macOS only
  - Python 3.11 or newer
  - Chrome and Safari
features:
  - title: Chrome and Safari
    body: Decrypts Chrome's cookie database with the key in your Keychain. Parses Safari's binary cookie file, with the SameSite flag.
  - title: A throwaway sign-in
    body: "`capture` opens Chrome on a new profile and keeps the cookies you sign in with, including session and HttpOnly cookies that never reach disk."
  - title: You say when it is done
    body: Wait for cookie names, values, a page URL or your own Python check. A settle window catches late cookies and chunks.
  - title: Replay it as the same browser
    body: "`--identity` prints the user agent, client hints and language of the browser that signed in, so a script can send the same requests."
  - title: Output a pipe can read
    body: Table, short, line and JSON formats. Cookies go to stdout and messages to stderr, so the output feeds a secret store.
  - title: A Python API
    body: "`capture`, `capture_session` and their async twins, with one exception and one exit code for each failure."
steps:
  - title: Install it
    body: Install cookietuner as a uv tool. It needs macOS and Python 3.11 or newer.
    code: |
      uv tool install cookietuner
    lang: sh
  - title: Read the cookies of a browser
    body: Pick a browser and, if you like, one exact domain.
    code: |
      cookietuner cookies -b safari -d example.com
    lang: sh
  - title: Capture a fresh sign-in
    body: Sign in by hand in the window that opens. cookietuner prints the cookies when the ones you named exist.
    code: |
      cookietuner capture --url https://example.com/login \
        -d example.com --until session_id -o json
    lang: sh
faq:
  - q: Does it work on Linux or Windows?
    a: No. cookietuner reads cookie stores that exist only on macOS. On any other system the command prints an error and exits with code 1.
  - q: Does it see my password?
    a: No. You sign in yourself in the Chrome window. cookietuner never types, fills or reads your credentials, and it deletes the profile when the capture ends.
  - q: Why does reading Chrome fail on macOS 27?
    a: On macOS 27 the folder of Chrome's cookies is restricted to Chrome itself, and Full Disk Access does not lift it. Read Safari with the exact subdomain, or use `capture`.
  - q: Does `-d example.com` include subdomains?
    a: No. The match is exact. A leading dot is ignored. To read `api.example.com`, name it in full.
  - q: Which browsers can capture use?
    a: Google Chrome only. It looks for the app in `/Applications` and in `~/Applications`. Without it, the capture exits with code 5.
  - q: Where do the values and the progress go?
    a: Cookie values go to stdout. Progress and errors go to stderr. A pipe to a secret store gets only the cookies.
---
