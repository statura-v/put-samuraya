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
    pages["tasks"] = repo / "README.md"
    pages["checks"] = repo / "CHECK.md"
    pages["glossary"] = repo / "theory/GLOSSARY.md"
    for path in sorted((repo / "projects").glob("*/[0-9][0-9]-*.md")):
        pages["task-" + path.stem[:2]] = path
    for path in sorted(root.parent.glob("[0-9][0-9]-*.md")):
        pages["rtl-" + path.stem[:2]] = path
    for path in sorted((repo / "projects").rglob("*.md")):
        if path not in pages.values():
            pages["lab-" + "-".join(path.relative_to(repo / "projects").with_suffix("").parts)] = path
    targets = {p: k for k, p in pages.items()}
    targets[(root / "README.md").resolve()] = "home"
    source = (repo / "docs/steps.js").read_text(encoding="utf-8")
    phases = json.loads(source.split("const phases = ", 1)[1].strip().removesuffix(";"))
    lessons = {s["doc"]: s["id"] for phase in phases for s in phase["steps"]}
    projects = {s: key for s, key in lessons.items() if "PROJECTS.md#" in s}

    def render(path):
        source = path.read_text(encoding="utf-8").strip()
        source = source.split("<!-- interactive-links -->")[0].rstrip()
        header, body = source.split("\n", 1)
        markup = markdown.markdown(body, extensions=["fenced_code", "tables", "sane_lists"])

        def rebase(match):
            attr, href = match[1], unescape(match[2])
            url = urlsplit(href)
            if href.startswith("https://statura-v.github.io/put-samuraya/book.html"):
                return attr + '="../../docs/book.html' + ("#" + url.fragment if url.fragment else "") + '"'
            if href.startswith("https://statura-v.github.io/put-samuraya/labs.html"):
                return attr + '="../../docs/labs.html' + ("#" + url.fragment if url.fragment else "") + '"'
            if href.startswith("https://statura-v.github.io/put-samuraya/"):
                return attr + '="../../docs/index.html' + ("#" + url.fragment if url.fragment else "") + '"'
            if url.scheme or url.netloc or not url.path:
                return match[0]
            dest = (path.parent / url.path).resolve()
            relative = dest.relative_to(repo).as_posix()
            if relative + "#" + url.fragment in projects:
                value = "#lesson-" + projects[relative + "#" + url.fragment]
            elif dest in targets:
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
        lesson = lessons.get(path.relative_to(repo).as_posix())
        documents.append(dict(slug=slug, title=title, part=parts.get(n, ""), n=n, body=body, lesson=lesson))
        if slug == "projects":
            sections = re.split(r"<h2>([1-4])\. (.*?)</h2>", body)
            assert len(sections) == 13, "Expected four projects"
            for i in range(1, len(sections), 3):
                number, heading, content = sections[i:i + 3]
                key, = [v for k, v in projects.items() if "#" + number + "-" in k]
                documents.append(dict(slug="lesson-" + key, title=unescape(heading),
                                      part="Проект " + number, n=0, body=content))
    data = json.dumps(documents, ensure_ascii=False).replace("<", "\\u003c")
    content = template.replace("<!--COURSE_DATA-->", data)
    content = content.replace("<!--EXPERIMENTS_JS-->", (root / "experiments.js").read_text(encoding="utf-8"))
    (root / "workbench.html").write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1])
