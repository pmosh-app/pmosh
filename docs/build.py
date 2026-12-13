#!/usr/bin/env python3
"""Writes the site's pages: docs/NAME.html from each docs/NAME.md, and docs/index.html from the README.

    python3 docs/build.py        (needs the python package markdown: pip install markdown)

The .md files are the source and read well on GitHub; the .html files are what the Pages site serves from docs/
as they are (docs/.nojekyll turns off Pages' own build). A link to another guide (NAME.md) becomes NAME.html; a link
out of docs/ (the README, host/, hooks/, LICENSE) becomes its address on GitHub, since the site holds docs/ only.
"""
import html
import os
import re

import markdown

DOCS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(DOCS)
REPO = "https://github.com/pmosh-app/pmosh"
STORE = "https://apps.apple.com/app/id6788939205"

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><a href="index.html">pmosh</a> <a href="index.html#guides">Guides</a> <a href="{store}">App Store</a> <a href="{repo}">GitHub</a></header>
<main>
{body}
</main>
<footer>pmosh is not made by, endorsed by or partnered with Anthropic or OpenAI. <a href="{repo}">The repository</a> holds these pages, the programs for your server and the Claude Code plugin, under the MIT licence.</footer>
</body>
</html>
"""


def link(target, from_readme):
    if re.match(r"^[a-z]+:", target) or target.startswith("#"):
        return target
    path, _, frag = target.partition("#")
    frag = ("#" + frag) if frag else ""
    rel = os.path.normpath(os.path.join(ROOT if from_readme else DOCS, path))
    if os.path.dirname(rel) == DOCS:
        name = os.path.basename(rel)
        return (name[:-3] + ".html" if name.endswith(".md") else name) + frag
    where = os.path.relpath(rel, ROOT)
    kind = "tree" if os.path.isdir(rel) else "blob"
    return "%s/%s/main/%s%s" % (REPO, kind, where, frag)


def page(md_path, out_name, from_readme=False):
    with open(md_path, encoding="utf-8") as f:
        text = f.read()
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    body = markdown.markdown(text, extensions=["tables", "fenced_code"], output_format="html")
    body = re.sub(r'(href|src)="([^"]+)"', lambda m: '%s="%s"' % (m.group(1), link(html.unescape(m.group(2)), from_readme)), body)
    if from_readme:
        body = body.replace("<h2>Guides</h2>", '<h2 id="guides">Guides</h2>')
    out = PAGE.format(title=html.escape(title if title != "pmosh" else "pmosh: tabs for tmux on your iPhone"), body=body,
                      store=STORE, repo=REPO)
    with open(os.path.join(DOCS, out_name), "w", encoding="utf-8") as f:
        f.write(out)
    return out_name


def main():
    made = [page(os.path.join(ROOT, "README.md"), "index.html", from_readme=True)]
    for name in sorted(os.listdir(DOCS)):
        if name.endswith(".md") and name != "AGENTS.md":
            made.append(page(os.path.join(DOCS, name), name[:-3] + ".html"))
    print("\n".join(made))


if __name__ == "__main__":
    main()
