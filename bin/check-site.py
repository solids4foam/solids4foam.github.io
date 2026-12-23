#!/usr/bin/env python3
"""Check a built site: bin/check-site.py <directory of the built site>

Errors, for which the script exits with 1:

- a page listed in bin/docs-manifest.txt, or a page of KEY_PAGES, was not built;
- a page with redirect_to in its front matter does not redirect, or redirects
  to a page that does not exist;
- a link, anchor or image within the site does not exist.

Warnings, which do not fail the check:

- the same broken links, in a page published from solids4foam: they need fixing
  in its README there;
- maths or a link that is left as raw text.

Only the text of each page is checked, not the menu. Links to other sites are
not followed. Run it from the top of the repository.
"""

import html
import os
import posixpath
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote

KEY_PAGES = [
    "index.html",
    "installation/index.html",
    "documentation/overview.html",
    "tutorials/index.html",
    "about/index.html",
]
SITE = re.compile(
    r"(?:https?:)?//(?:(?:www\.)?solids4foam\.com|solids4foam\.github\.io)(?=/|$)"
)
EXTERNAL = re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//")
RAW_TEXT = [
    ("maths", re.compile(r"\$\$")),
    ("link", re.compile(r"\]\(https?://")),
]


class Page(HTMLParser):
    """The anchors of a page, and the links and text of its article."""

    def __init__(self, text):
        super().__init__()
        self.anchors = set()
        self.links = []
        self.text = []
        self.in_article = False
        self.code_depth = 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("id", "name"):
            if attrs.get(key):
                self.anchors.add(attrs[key])
        if attrs.get("itemprop") == "articleBody":
            self.in_article = True
        elif attrs.get("role") == "contentinfo":
            self.in_article = False
        if self.in_article:
            for key in ("href", "src"):
                if attrs.get(key):
                    self.links.append(attrs[key])
        if tag in ("code", "pre", "script", "style"):
            self.code_depth += 1

    def handle_endtag(self, tag):
        if tag in ("code", "pre", "script", "style"):
            self.code_depth = max(0, self.code_depth - 1)

    def handle_data(self, data):
        if self.in_article and not self.code_depth:
            self.text.append(data)


def output_path(source):
    """The path, in the built site, of the page with this Markdown file."""
    folder, name = os.path.split(source)
    name = "index.html" if name == "README.md" else name[:-3] + ".html"
    return os.path.join(folder, name)


def local(url):
    """The URL without the address of this site, if it has it."""
    return SITE.sub("", url) or "/"


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit("usage: bin/check-site.py <directory of the built site>")
    root = os.path.normpath(sys.argv[1])
    errors = []
    warnings = []

    def built(path):
        """The built file for a path from the site root, or None."""
        # As in a browser, ".." cannot climb above the root
        path = posixpath.normpath("/" + path).lstrip("/")
        path = os.path.normpath(os.path.join(root, path))
        if os.path.isdir(path):
            path = os.path.join(path, "index.html")
        return path if os.path.isfile(path) else None

    # The pages that must be there
    published = set()
    for line in read("bin/docs-manifest.txt").splitlines():
        if line.strip() and not line.startswith(("#", "_snippets/")):
            published.add(output_path(line.split()[0]))
    for path in sorted(published | set(KEY_PAGES)):
        if not built(path):
            errors.append(f"{path}: not built")

    # The redirects
    skip = {root, "imported", "node_modules"}
    for folder, folders, files in os.walk("."):
        folders[:] = [
            d for d in folders
            if not d.startswith(".")
            and os.path.normpath(os.path.join(folder, d)) not in skip
        ]
        for name in files:
            source = os.path.normpath(os.path.join(folder, name))
            if not name.endswith(".md") or os.path.islink(source):
                continue
            front = re.match(r"---\n(.*?)\n---", read(source), re.S)
            target = front and re.search(
                r"^redirect_to: *(\S+)", front[1], re.M
            )
            if not target:
                continue
            path = output_path(source)
            # The plugin takes a target without an address from the site root
            target = local(target[1].strip("\"'"))
            if not EXTERNAL.match(target):
                target = "/" + target.lstrip("/")
            page = built(path)
            refresh = page and re.search(
                r'http-equiv="refresh" content="0; url=([^"]*)"', read(page)
            )
            if not refresh or local(html.unescape(refresh[1])) != target:
                errors.append(f"{path}: does not redirect to {target}")
            elif not EXTERNAL.match(target):
                if not built(unquote(re.split("[?#]", target)[0])):
                    errors.append(
                        f"{path}: redirects to {target}, which does not exist"
                    )

    # The links, anchors, images and text of every page
    pages = {}
    for folder, _, files in os.walk(root):
        for name in files:
            if name.endswith(".html"):
                path = os.path.join(folder, name)
                pages[path] = Page(read(path))

    for path, page in sorted(pages.items()):
        name = os.path.relpath(path, root)
        faults = warnings if name in published else errors
        for link in page.links:
            url = local(link)
            if EXTERNAL.match(url):
                continue
            url, _, anchor = url.partition("#")
            url = unquote(url.partition("?")[0])
            anchor = unquote(anchor)
            if not url:
                target = path
            elif url.startswith("/"):
                target = built(url)
            else:
                target = built(os.path.join(os.path.dirname(name), url))
            if not target:
                faults.append(f"{name}: broken link {link}")
            elif anchor and anchor != "top" and target in pages:
                if anchor not in pages[target].anchors:
                    faults.append(f"{name}: no such anchor {link}")

        text = " ".join(" ".join(page.text).split())
        text = re.sub(r"\\\(.*?\\\)|\\\[.*?\\\]", "", text)
        for kind, pattern in RAW_TEXT:
            found = pattern.search(text)
            if found:
                near = text[max(0, found.start() - 40):found.end() + 40]
                warnings.append(f"{name}: raw {kind}: {near}")

    actions = os.environ.get("GITHUB_ACTIONS") == "true"
    for level, faults in (("warning", warnings), ("error", errors)):
        for fault in dict.fromkeys(faults):
            print(f"::{level}::{fault}" if actions else f"{level}: {fault}")
    print(
        f"{len(pages)} pages checked: {len(set(errors))} errors,"
        f" {len(set(warnings))} warnings"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
