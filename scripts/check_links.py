"""Check the links in this repository's Markdown files and issue templates.

Relative links must name a file that exists; web links must answer. Test fixtures are skipped: some are broken on purpose.

Usage: python3 scripts/check_links.py   (from the repository root; exits 1 on any broken link)
Tests: python3 -m unittest tests/test_check_templates.py
"""

import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Private on purpose: a signed-out reader, this check included, gets "not found". Each covers what is under it.
PRIVATE = (
    "https://github.com/contact-os/email-os",
    "https://github.com/contact-os/telephony-mcp",
    "https://github.com/moraph-com/factory",  # the writing standard the templates name
)
# This repository's own files are looked for in the checkout, so a pull request may add a file and link it.
OWN = re.compile(r"https://github\.com/contact-os/\.github/(?:blob|tree)/main/([^?#]+)")
# The site answered but turns robots away: not proof that the link is broken.
REFUSED = (401, 403, 429)
WEB = re.compile(r"https?://[^\s<>\"'`)\]|]+")
RELATIVE = re.compile(r"\]\(\s*<?([^\s)>]+)")


def problem(url):
    """None when the link works, else (is it broken, why)."""
    for attempt in range(3):
        if attempt:
            time.sleep(5 * attempt)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; link check)"})
            with urllib.request.urlopen(request, timeout=20):
                return None
        except urllib.error.HTTPError as error:
            result = (error.code not in REFUSED, f"HTTP {error.code}")
            if error.code in (404, 410):
                break
        except (OSError, ValueError) as error:
            result = (True, str(getattr(error, "reason", error)))
        except Exception as error:
            result = (True, repr(error))
    return result


def anchors(md, cache={}):
    """The #section names GitHub gives a Markdown file's headings: lowercase, punctuation dropped, spaces to -,
    a repeated heading numbered -1, -2 and so on; plus any explicit <a name=...> or id=... in the file."""
    if md not in cache:
        names, seen = set(), {}
        text = md.read_text(encoding="utf-8")
        for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", re.sub(r"(?ms)^```.*?^```", "", text), re.M):
            plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
            plain = re.sub(r"<[^>]+>", "", plain).replace("`", "")
            slug = re.sub(r"[^\w\- ]", "", plain.strip().lower()).replace(" ", "-")
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            names.add(slug if count == 0 else f"{slug}-{count}")
        names.update(n.lower() for n in re.findall(r"<a\s+(?:name|id)=[\"']([^\"']+)[\"']", text))
        cache[md] = names
    return cache[md]


def scan(name, root="."):
    """Return (web links as (url, line), broken relative links as (target, line)) in one file, named from root."""
    root = pathlib.Path(root)
    path = pathlib.Path(name)
    web, broken = [], []
    for number, line in enumerate((root / path).read_text(encoding="utf-8").splitlines(), 1):
        for url in WEB.findall(line):
            web.append((url.rstrip(".,;:!?*_"), number))
        if path.suffix != ".md":
            continue
        for target in RELATIVE.findall(line):
            if re.match(r"[a-z][a-z0-9+.-]*:|//", target, re.I):
                continue
            file = urllib.parse.unquote(re.split(r"[?#]", target)[0])
            where = root / path if not file else root / (pathlib.Path(file.lstrip("/")) if file.startswith("/") else path.parent / file)
            if not where.exists():
                broken.append((target, number))
                continue
            # The #section part of a link to one of this repository's Markdown files (or within the file itself) must
            # name one of its headings, or the reader lands at the top of the page.
            fragment = urllib.parse.unquote(target.split("#", 1)[1]) if "#" in target else ""
            if fragment and where.suffix == ".md" and where.is_file() and fragment.lower() not in anchors(where):
                broken.append((target, number))
    return web, broken


def main():
    listed = subprocess.run(
        ["git", "ls-files", "-z", "*.md", ".github/ISSUE_TEMPLATE/*", ":(exclude)tests/fixtures"],
        check=True, capture_output=True, text=True,
    )
    links, broken = {}, 0
    for name in filter(None, listed.stdout.split("\0")):
        web, relative = scan(name)
        for url, number in web:
            links.setdefault(url, []).append((name, number))
        for target, number in relative:
            broken += 1
            print(f"::error file={name},line={number}::Broken link {target}: no such file")

    for url, places in sorted(links.items()):
        if any(url == p or url.startswith((p + "/", p + "#", p + "?")) for p in PRIVATE):
            print(f"private  {url}")
            continue
        own = OWN.match(url)
        if own:
            found = pathlib.Path(urllib.parse.unquote(own[1])).exists()
            result = None if found else (True, "no such file in this repository")
        else:
            result = problem(url)
        if result is None:
            print(f"ok       {url}")
            continue
        broken += result[0]
        for name, number in places:
            if result[0]:
                print(f"::error file={name},line={number}::Broken link {url}: {result[1]}")
            else:
                print(f"::warning file={name},line={number}::Could not check {url}: {result[1]}")

    print(f"{len(links)} web links checked, {broken} broken links in all")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
