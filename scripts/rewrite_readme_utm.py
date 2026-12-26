#!/usr/bin/env python3
"""Rewrite attribution parameters on serqo.io links in a README that is about to be packaged.

Repository READMEs use ``utm_source=github&utm_medium=readme``. PyPI renders the same README, so
GitHub attribution would misreport package-page clicks. The release workflow runs this script
immediately before building distributions so the wheel/sdist metadata and PyPI description use
``utm_source=pypi&utm_medium=package``. It modifies the working copy in the ephemeral CI workspace;
do not commit the rewritten file.

Usage: python3 scripts/rewrite_readme_utm.py <source> <medium> <campaign> [file]
"""

import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TOKEN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
LINK_RE = re.compile(r"(\]\()(https://serqo\.io[^)\s]*)")
AUTOLINK_RE = re.compile(r"<(https://serqo\.io[^>\s]*)>")


def rewrite_url(raw: str, source: str, medium: str, campaign: str) -> str:
    """Replace UTM source/medium/campaign on one serqo.io URL while preserving path, other params and hash.

    README-position utm_content/utm_term are dropped so package attribution is not mixed with
    README label positions.
    """
    parts = urlsplit(raw)
    if parts.scheme != "https" or parts.netloc != "serqo.io":
        return raw
    params = [(key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True)
              if key not in ("utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term")]
    params.extend([("utm_source", source), ("utm_medium", medium), ("utm_campaign", campaign)])
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(params), parts.fragment))


def rewrite_markdown(text: str, source: str, medium: str, campaign: str) -> str:
    """Rewrite markdown links and autolinks line by line, skipping fenced code blocks."""
    lines = []
    in_fence = False
    for line in text.split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            lines.append(line)
            continue
        if in_fence:
            lines.append(line)
            continue
        line = LINK_RE.sub(lambda m: m.group(1) + rewrite_url(m.group(2), source, medium, campaign), line)
        line = AUTOLINK_RE.sub(lambda m: "<" + rewrite_url(m.group(1), source, medium, campaign) + ">", line)
        lines.append(line)
    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) < 4 or not all(TOKEN.match(value) for value in sys.argv[1:4]):
        print("Usage: python3 scripts/rewrite_readme_utm.py <source> <medium> <campaign> [file]", file=sys.stderr)
        return 1
    source, medium, campaign = sys.argv[1:4]
    path = sys.argv[4] if len(sys.argv) > 4 else "README.md"
    # newline="" preserves CRLF line endings exactly when rewriting markdown files.
    with open(path, encoding="utf-8", newline="") as handle:
        original = handle.read()
    updated = rewrite_markdown(original, source, medium, campaign)
    if updated != original:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
