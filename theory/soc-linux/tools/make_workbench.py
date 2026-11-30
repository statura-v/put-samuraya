"""Render the offline reader. Run from anywhere with Python and Markdown installed."""

import json
import os
import posixpath
import re
from html import unescape, escape
from pathlib import Path
from urllib.parse import urlsplit

import markdown


def build(root):
    root = Path(root).resolve()
    template = (root / "tools/reader.html.in").read_text(encoding="utf-8")
    chapters = sorted((root / "chapters").glob("[0-9][0-9].md"))
    assert len(chapters) == 47, "Expected 47 chapter files"
    titles = (root / "README.md").read_text(encoding="utf-8")
    parts = {}
    part = ""
    for line in titles.splitlines():
        if line.startswith("### "):
            part = line[4:]
        match = re.match(r"^- \[(\d+)\. ", line)
        if match:
            parts[int(match[1])] = part
    pages = {f"chapter-{int(p.stem)}": p for p in chapters}
    pages.update({key: root / (key.upper() + ".md") for key in
                  ("projects", "hardware", "reading", "inventory", "progress")})
    repo = root.parents[1]
    pages.update({"rtl": root / "examples/rtl/README.md", "driver": root / "examples/README-driver.md",
                  "roadmap": repo / "ROADMAP.md", "axis-lab": repo / "projects/01-axis/README.md",
                  "bpsk-lab": repo / "projects/02-bpsk/README.md", "foundations": root.parent / "README.md"})
    for path in sorted(root.parent.glob("[0-9][0-9]-*.md")):
        pages["rtl-" + path.stem[:2]] = path
    targets = {p: k for k, p in pages.items()}
    targets[(root / "README.md").resolve()] = "home"

    def render(path):
        source = path.read_text(encoding="utf-8").strip()
        header, body = source.split("\n", 1)
        markup = markdown.markdown(body, extensions=["fenced_code", "tables", "sane_lists"])

        def rebase(match):
            attr, href = match[1], unescape(match[2])
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                return match[0]
            dest = (path.parent / url.path).resolve()
            if dest in targets:
                value = "#" + targets[dest]
            else:
                value = posixpath.normpath(posixpath.join(Path(os.path.relpath(path.parent,root)).as_posix(), url.path))
                if url.fragment:
                    value += "#" + url.fragment
            return attr+'="' + escape(value, quote=True) + '"'

        markup = re.sub(r'\b(href|src)="([^"]+)"', rebase, markup)
        markup = markup.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
        return header.lstrip("# ").strip(), markup

    documents = []
    for slug, path in pages.items():
        title, body = render(path)
        n = int(slug[8:]) if slug.startswith("chapter-") else 0
        documents.append(dict(slug=slug, title=title, part=parts.get(n, ""), n=n, body=body))
    data = json.dumps(documents, ensure_ascii=False).replace("<", "\\u003c")
    content = template.replace("<!--COURSE_DATA-->", data)
    content = content.replace("<!--EXPERIMENTS_JS-->", (root / "experiments.js").read_text(encoding="utf-8"))
    (root / "workbench.html").write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1])
