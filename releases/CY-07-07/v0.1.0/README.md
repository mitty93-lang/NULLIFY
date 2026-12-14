# TextHarbor v0.1.0

## About
Read saved HTML as inert text without opening a browser or loading images, links or scripts. Help-desk and outreach staff can pull an excerpt from a webpage export for offline review. Public fixtures show exactly what the converter keeps.

## Quick start
Unzip and run `python textharbor.py example.html` with Python 3.9+, substituting a local UTF-8 HTML export. The provided example yields a heading and plain sentence; script, image attributes and comment content are omitted. Output is JSON, including plain_text, removed container counts and a truncation indicator. Use `--limit 12000` to set a character cap. Run `python tests.py` to reproduce qualification.

## Handle output as text
The converter drops markup and attributes, suppresses script and other active-style containers, strips formatting controls and keeps printable text. Render plain_text as text, never as HTML: encoded angle brackets are valid text output. It can preserve URLs that are text, never fetches them and does not determine whether they are safe. It does not emulate CSS or a browser DOM, and a malformed suppressed container can discard the rest of a document. It reads only the named file and does not build or connect to a remote browser.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
