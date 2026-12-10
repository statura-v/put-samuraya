"""Собрать PDF курса со всеми страницами исходного атласа и проверить результат.

Python 3.10+:
    python -m pip install Markdown PyMuPDF playwright
    python -X utf8 theory/soc-linux/tools/make_pdf.py

В Windows используется установленный Microsoft Edge. На другой системе
укажите путь --edge к Chromium или установите браузер Playwright командой
python -m playwright install chromium. Ключи --repo, --atlas и --output
позволяют воспроизвести сборку вне дерева материалов.
"""
import argparse
import base64
import html
import os
import re
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "pydeps"))
import markdown
import pymupdf as fitz
from playwright.sync_api import sync_playwright


BASE = "https://course-nav.invalid/"
CSS = """
@page {size: A4; margin: 14mm 17mm 17mm 17mm}
* {box-sizing:border-box}
body {font:10.25pt/1.41 'Segoe UI',Arial,sans-serif; color:#172e37; margin:0}
section {break-before:page}
section:first-child {break-before:auto}
.flow {break-before:auto;padding-top:13pt}
.chapter-heading {break-inside:avoid;break-after:avoid}
.kicker {font-size:8.2pt; letter-spacing:1.35px; font-weight:700; color:#08776e;
 border-top:2.1pt solid #08776e; padding-top:8pt; margin-bottom:8pt; break-after:avoid}
h1,h2,h3,h4 {color:#113942;line-height:1.18;break-after:avoid;page-break-after:avoid}
h1 {font-size:24pt;letter-spacing:-.55px;margin:0 0 14pt;font-weight:650}
h2 {font-size:14.2pt;margin:12pt 0 4pt;font-weight:650}
h3 {font-size:11.8pt;margin:9pt 0 4pt}
p {margin:0 0 6pt;orphans:2;widows:2}
a {color:#006e6c;text-decoration:underline;text-decoration-color:#9dbfba;text-underline-offset:2px}
ul,ol {margin:3pt 0 7pt;padding-left:20pt}
li {margin:2pt 0;orphans:2;widows:2}
li p {margin:2pt 0}
table {border-collapse:collapse;width:100%;margin:5pt 0 9pt;font-size:8.6pt;line-height:1.32}
thead {display:table-header-group;color:#17474d}
th {background:#e6f0ee;text-align:left}
th,td {padding:4pt 5pt;border-bottom:.55pt solid #b9c9c7;overflow-wrap:anywhere;vertical-align:top}
tr {break-inside:avoid}
.reading th:first-child {width:23%}
.rtl-notes {font-size:9.75pt;line-height:1.30}
.rtl-notes h2 {margin-top:7pt}
.terms th:first-child,.terms td:first-child {width:15%;white-space:nowrap;font-weight:600}
code,pre {font-family:Consolas,'DejaVu Sans Mono',monospace}
code {font-size:.92em;color:#1c4c55;overflow-wrap:anywhere}
pre {background:#f0f5f4;border-left:2.5pt solid #5e9b94;margin:6pt 0 8pt;
 padding:7pt 8pt;font-size:8.7pt;line-height:1.30;white-space:pre-wrap;overflow-wrap:anywhere;
 box-decoration-break:clone;-webkit-box-decoration-break:clone;orphans:2;widows:2;tab-size:4}
pre code {font-size:inherit;color:inherit}
blockquote {margin:8pt 0;padding:3pt 9pt;border-left:2pt solid #6ca299}
img {display:block;width:100%;height:auto;max-height:236pt;object-fit:contain;break-inside:avoid}
figure {break-inside:avoid;margin:9pt 0 11pt}
figcaption {font-size:9pt;line-height:1.28;margin:5pt 0;color:#355462}
figure img {max-height:205pt}
.contents ol {margin:0;padding:0;list-style:none}
.contents li {display:flex;gap:8pt;align-items:baseline;margin:0;border-bottom:.4pt solid #c4d3d0;
 padding:2.7pt 0;font-size:10pt;break-inside:avoid}
.contents a {text-decoration:none;flex:1}
.contents .pageno {font-size:9.5pt;font-variant-numeric:tabular-nums;color:#31585b}
.contents h2 {font-size:12pt;margin-top:8pt}
.project-picks {display:grid;grid-template-columns:1fr 1fr;gap:3pt 13pt;
 font-size:8.7pt;line-height:1.24;margin-bottom:6pt}
.lead {font-size:14.5pt;line-height:1.34;color:#154b52;margin:8pt 0 16pt}
section {overflow-wrap:anywhere}
"""

esc = html.escape


@dataclass
class Part:
    key: str
    title: str
    kicker: str
    body: str
    source: Path | None = None
    level: int = 2


def md(text):
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])


def split_title(text):
    head, rest = text.lstrip("\ufeff\n").split("\n", 1)
    return head.lstrip("# ").strip(), rest.strip()


def read(path):
    return path.read_text(encoding="utf-8-sig")


def ref(key, label):
    return f'<a href="{BASE}{key}">{esc(label)}</a>'


def make_parts(root):
    course = root / "theory" / "soc-linux"
    intro = Part("intro", "От RTL до работающей Linux-системы", "УЧЕБНЫЙ КУРС", "",
                 level=1)
    intro.body = f"""
    <p class="lead">Проследи один отсчёт от вывода FPGA до процесса Linux и одну команду в обратную сторону.</p>
    <p>Иллюстрированный атлас на страницах 1–17 показывает, где выполняется первый код и откуда ядро получает описание платы. Дальше тот же путь разобран по слоям на примере TZT Zynq-7100 с FMC AD9361. Для сравнения оставь под рукой Diasom RK3568. У этих платформ различаются первые стадии загрузки, даже когда в конце обе показывают приглашение Linux.</p>
    <h2>С какого наблюдения начать</h2>
    <ul><li><b>Плата загрузилась с SD.</b> Сними ранний UART-лог, определи источник корневого раздела и модель живого Device Tree. Сопоставь увиденное со {ref("atlas","схемами атласа")} и {ref("c06","главой о Barebox")}.</li>
    <li><b>Изменился bitstream.</b> Сохрани XSA, выпиши окно своего IP из {ref("hardware","карты адресов")}, сравни его с DTS. Затем повтори одно чтение в bare-metal и в Linux.</li>
    <li><b>Появился поток I/Q.</b> Начни с известного счётчика кадров. Проследи владение буфером и подсчитай время до заполнения кольца по {ref("c38","бюджету тракта")}.</li></ul>
    <h2>Как работать с главой</h2>
    <p>Сначала зафиксируй ожидаемое наблюдение — слово регистра, UART-строку или число событий. Выполни опыт, сохрани схему подключения и идентификаторы сборки. Сравни ожидаемое с результатом и укажи, на какой границе их можно различить. На вопрос в конце главы ответь своим рисунком, расчётом или коротким журналом.</p>
    <p>{ref("nav1","Оглавление курса")} · {ref("p1","Сквозные проекты")} · {ref("library","Документы и исходные материалы")}</p>
    """
    navs = [Part("nav1", "Содержание курса", "НАВИГАЦИЯ  /  1 ИЗ 2", ""),
            Part("nav2", "Содержание и практика", "НАВИГАЦИЯ  /  2 ИЗ 2", "")]
    parts = [intro, *navs]
    hardware = course / "HARDWARE.md"
    title, body = split_title(read(hardware))
    parts.append(Part("hardware", title, "СТЕНД  /  КАРТА АДРЕСОВ", md(body), hardware))
    chaps = []
    for i in range(1, 48):
        path = course / "chapters" / f"{i:02}.md"
        title, body = split_title(read(path))
        p = Part(f"c{i:02}", title, f"ГЛАВА {i:02}  /  47", md(body), path)
        parts.append(p)
        chaps.append(p)
    parts.append(Part("basics", "Основы RTL и цифровой связи", "ПРАКТИКУМ НА ПК", "", level=1))
    for path in sorted(course.parent.glob("[0-9][0-9]-*.md")):
        title, body = split_title(read(path))
        number = path.name[:2]
        parts.append(Part("f" + number, title, "ОСНОВЫ  /  " + number, md(body), path))
    projects = course / "PROJECTS.md"
    chunks = re.split(r"(?m)^## (?=\d+\.)", read(projects))
    assert len(chunks) == 5, projects
    _, intro_projects = split_title(chunks[0])
    for i, chunk in enumerate(chunks[1:], 1):
        title, body = split_title(chunk)
        body = (intro_projects + "\n\n" if i == 1 else "") + body
        parts.append(Part(f"p{i}", title, f"СКВОЗНОЙ ПРОЕКТ  /  {i} ИЗ 4",
                          md(body), projects if i == 1 else None))
    # Keep links in each project relative to the same Markdown directory.
    for p in parts:
        if p.key.startswith("p") and p.key[1:].isdigit():
            p.source = projects
    reading = course / "READING.md"
    glossary = course.parent / "GLOSSARY.md"
    title, body = split_title(read(glossary))
    parts.append(Part("glossary", title, "СПРАВОЧНИК  /  ТЕРМИНЫ", md(body), glossary, level=1))
    if reading.is_file():
        title, body = split_title(read(reading))
        parts.append(Part("reading", title, "БИБЛИОТЕКА  /  КАК ЧИТАТЬ", md(body), reading))
    title = "Документы и исходные материалы"
    parts.append(Part("library", title, "БИБЛИОТЕКА  /  НАВИГАЦИЯ", ""))
    ex = course / "examples"
    files = sorted(p for p in ex.iterdir() if p.is_file() and
                   (p.suffix in {".c",".py",".md",".dts",".dtsi",".h"} or p.name == "Kbuild"))
    rtl_readme = ex / "rtl" / "README.md"
    if rtl_readme.is_file():
        files.append(rtl_readme)
    for i, path in enumerate(files):
        data = read(path)
        if path.suffix == ".md":
            title, body = split_title(data)
            body = md(body)
        else:
            title, body = path.name, f'<pre><code>{esc(data.rstrip())}</code></pre>'
        parts.append(Part(f"ex{i}", title, "ПРИЛОЖЕНИЕ  /  ИСХОДНЫЕ ФАЙЛЫ", body, path))
    return parts, chaps, course


def prepare_links(parts, course, root):
    by_path = {}
    for p in parts:
        if p.source:
            by_path.setdefault(p.source.resolve(), p.key)
    by_path[(course/"materials/rk3568-zynq-boot-guide.pdf").resolve()] = "atlas"
    by_path[(course/"README.md").resolve()] = "intro"
    by_path[(course.parent/"README.md").resolve()] = "basics"
    local = set()
    for part in parts:
        if not part.source:
            continue
        def relink(m):
            target = html.unescape(m[1])
            url = urlsplit(target)
            if url.scheme in {"http","https","mailto"}:
                return m[0]
            if url.scheme or target.startswith("//"):
                raise ValueError(f"Unexpected URL {target} in {part.source}")
            path = (part.source.parent / unquote(url.path)).resolve() if url.path else part.source.resolve()
            key = by_path.get(path)
            if not key:
                local.add(str(path.relative_to(root)).replace("\\","/"))
            return f'<a href="{BASE}{key or "library"}"'
        part.body = re.sub(r'<a href="([^"]+)"', relink, part.body)
        def image(match):
            path = (part.source.parent / unquote(html.unescape(match[1]))).resolve()
            if not path.is_relative_to(root) or path.suffix not in {".svg", ".png"}:
                raise ValueError(f"Unexpected figure: {path}")
            mime = "image/svg+xml" if path.suffix == ".svg" else "image/png"
            data = base64.b64encode(path.read_bytes()).decode("ascii")
            return f'src="data:{mime};base64,{data}"'
        part.body = re.sub(r'src="([^"]+)"', image, part.body)
        part.body = re.sub(r'<p>(<img [^>]+>)</p>\s*<p><em>(.*?)</em></p>',
                           r'<figure>\1<figcaption>\2</figcaption></figure>', part.body)
    library = next(p for p in parts if p.key == "library")
    examples = [p for p in parts if p.key.startswith("ex")]
    web = [
        ("AMD UG585", "https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM", "порт PS–PL, GIC, MMU и загрузка Zynq-7000"),
        ("ADI AXI DMAC", "https://analogdevicesinc.github.io/hdl/library/axi_dmac/", "синтезируемые параметры и семантика регистров"),
        ("Devicetree Specification", "https://devicetree-specification.readthedocs.io/en/stable/", "ячейки, адреса и правила представления дерева"),
        ("Linux DMA API HOWTO", "https://docs.kernel.org/core-api/dma-api-howto.html", "отображение DMA и владение буфером"),
        ("Linux Driver Model", "https://docs.kernel.org/driver-api/driver-model/overview.html", "устройства, шины и связывание драйверов"),
        ("Trusted Firmware-A", "https://trustedfirmware-a.readthedocs.io/en/stable/", "стадии загрузки и службы EL3")]
    library.body = "<p>Сверяй версию схемы и IP со своим XSA. Документация устанавливает контракт; наблюдение в UART, ILA или Linux показывает результат конкретной сборки.</p><ul>"+"".join(f'<li><a href="{u}">{esc(t)}</a> — {esc(d)}.</li>' for t,u,d in web)+"</ul>"
    if any(p.key=="reading" for p in parts):
        library.body += f'<p>{ref("reading","Указатель литературы и последовательность чтения")}.</p>'
    library.body += '<h2>Примеры из каталога examples</h2><ul>' + "".join(
        f'<li>{ref(p.key,p.source.relative_to(course / "examples").as_posix())}</li>' for p in examples)+"</ul>"
    if local:
        library.body += '<h2>Другие файлы репозитория</h2><p>Пути к упражнениям и материалам для самостоятельной работы указаны от корня репозитория.</p><ul>'+"".join(f'<li><code>{esc(t)}</code></li>' for t in sorted(local))+"</ul>"


def populate_nav(parts, chaps, pages):
    def listing(items):
        return '<ol>'+''.join(f'<li>{ref(p.key, p.title)}<b class="pageno">{pages.get(p.key,"…")}</b></li>' for p in items)+'</ol>'
    ix={p.key:p for p in parts}
    def group(label, items):
        return '<h2>'+esc(label)+'</h2>'+listing(items)
    nav1 = group("Стенд", [ix["hardware"]])
    for name, a, b in [("SoC, память и загрузка",0,7),("AXI, адреса и кэш",7,16),("Процессы и системные вызовы",16,23)]:
        nav1 += group(name,chaps[a:b])
    nav2 = ""
    for name,a,b in [("Device Tree и драйверы Linux",23,32),("DMA, память и поток I/Q",32,38),("Режимы CPU, сборка и отладка",38,47)]:
        nav2 += group(name,chaps[a:b])
    projects = [ix[f"p{i}"] for i in range(1,5)]
    nav2 += '<h2>Сквозные проекты</h2><div class="project-picks">' + ''.join(
        f'<div>{ref(p.key,p.title)} · {pages.get(p.key,"…")}</div>' for p in projects)+'</div>'
    fundamentals = [p for p in parts if re.fullmatch(r"f\d+", p.key)]
    ix["basics"].body = ('<p class="lead">От фронта такта до одного пакета в цифровом канале.</p>'
                         + '<div class="contents">' + listing(fundamentals + [ix["glossary"]]) + '</div>')
    nav2 += '<p style="font-size:9pt">'+ref("basics","12 глав RTL и ЦОС")+f' · {pages.get("basics","…")} &nbsp; / &nbsp; '
    nav2 += ref("library","Примеры и справка")+f' · {pages.get("library","…")}'
    if "reading" in ix:
        nav2 += ' &nbsp; / &nbsp; '+ref("reading","Путеводитель по источникам")+f' · {pages.get("reading","…")}'
    nav2 += '</p>'
    ix["nav1"].body = '<div class="contents">'+nav1+'</div>'
    ix["nav2"].body = '<div class="contents">'+nav2+'</div>'


def render(browser_page, parts):
    # Each thematic block opens a fresh page. Subsequent chapters can start
    # on the same sheet as the closing exercise of the previous chapter.
    starts_group = {"c01","c03","c10","c17","c21","c26","c31","c33","c42","c45","p1","ex0"}
    def section(p):
        flow = p.key.startswith(("c","ex","f")) or p.key in {"library","basics"} or bool(re.fullmatch(r"p\d+",p.key))
        cls = "flow" if flow and p.key not in starts_group else ""
        if p.key=="reading": cls += " reading"
        if p.key=="glossary": cls += " terms"
        if p.source and p.source.parent.name=="rtl": cls += " rtl-notes"
        return (f'<section class="{cls}"><div class="chapter-heading"><div class="kicker">{esc(p.kicker)}</div>'
                f'<h1>{esc(p.title)}</h1></div>{p.body}</section>')
    body = ''.join(section(p) for p in parts)
    browser_page.set_content(f'<!doctype html><html lang="ru"><meta charset="utf-8"><style>{CSS}</style><body>{body}</body></html>',wait_until="load")
    if not browser_page.evaluate("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)"):
        raise ValueError("A book illustration did not render")
    data = browser_page.pdf(print_background=True, prefer_css_page_size=True, outline=True, tagged=True)
    d = fitz.open(stream=data, filetype="pdf")
    headings = [r for r in d.get_toc(simple=False) if r[0]==1]
    if len(headings)!=len(parts):
        raise ValueError((len(headings),len(parts),[r[1] for r in headings]))
    starts = {}
    positions = {}
    for p,(_,t,n,dest) in zip(parts,headings):
        if ''.join(t.split()) != ''.join(p.title.split()):
            raise ValueError((p.title,t))
        starts[p.key] = n
        positions[p.key] = max(0, dest["to"].y - 34)
    return d, starts, positions


def tokens(text):
    return Counter(re.findall(r"[а-яёa-z0-9]{3,}", text.casefold()))


def validate(output, old, parts, numbers, positions):
    d=fitz.open(output)
    bad=[]
    counts=Counter()
    old_links = [len(p.get_links()) for p in old]
    assert old_links == [len(d[i].get_links()) for i in range(len(old))]
    for i in range(len(old)):
        assert old[i].get_text() == d[i].get_text()
    for page in d:
        for link in page.get_links():
            counts[link["kind"]]+=1
            if link["kind"] == fitz.LINK_GOTO:
                if not 0 <= link["page"] < len(d): bad.append((page.number,link))
            if "uri" in link and (BASE in link["uri"] or link["uri"].startswith("file:")): bad.append((page.number,link))
    assert not bad,bad
    coverage=[]
    verified_chars=0
    for i,p in enumerate(parts):
        if not re.fullmatch(r"[cfp]\d+",p.key): continue
        start = numbers[p.key]-1
        following = parts[i+1] if i+1<len(parts) else None
        end = numbers[following.key]-1 if following else len(d)-1
        blocks = []
        for j in range(start,end+1):
            page = d[j]
            bottom = positions[following.key]+5 if j==end and following else page.rect.height-35
            top = positions[p.key] if j==start else 0
            blocks.append(page.get_text(clip=fitz.Rect(0,top,page.rect.width,bottom)))
        extracted = " ".join(blocks)
        visible = html.unescape(re.sub("<[^>]+>", " ", p.body))
        got = tokens(extracted)
        wanted = tokens(visible)
        ratio = sum((wanted & got).values())/max(1,sum(wanted.values()))
        coverage.append((ratio,p.key))
        # Inline style changes and wrapped tokens may split a word in PDF
        # extraction. Check every alphanumeric character, in source order.
        characters = iter(re.sub(r"[^\w]+","",extracted.casefold()))
        expected = re.sub(r"[^\w]+","",visible.casefold())
        if not all(ch in characters for ch in expected):
            raise ValueError(f"Text lost or reordered in {p.key}")
        verified_chars += len(expected)
    assert min(coverage)[0] > .96,sorted(coverage)[:5]
    print(f'{len(d)} pages, {len(d.get_toc())} bookmarks, link kinds {dict(counts)}, '
          f'{len(old_links)} atlas pages / {sum(old_links)} original links retained; '
          f'all {verified_chars:,} alphanumeric characters retained in order '
          f'across {len(coverage)} chapter/project bodies',flush=True)
    d.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    installed = HERE.name == "tools" and (HERE.parent/"chapters").is_dir()
    parser.add_argument("--repo",type=Path,default=HERE.parents[2] if installed else Path.cwd())
    parser.add_argument("--output",type=Path)
    parser.add_argument("--atlas",type=Path)
    parser.add_argument("--edge",type=Path,default=Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"))
    args=parser.parse_args()
    root=args.repo.resolve()
    parts,chaps,course=make_parts(root)
    args.output = args.output or ((course/"materials") if installed else (HERE.parents[1]/"outputs"))/"rk3568-zynq-boot-guide.pdf"
    args.atlas = args.atlas or (course/"materials/atlas-dtb-source.pdf" if installed else HERE/"original-atlas.pdf")
    prepare_links(parts,course,root)
    old=fitz.open(args.atlas)
    assert len(old)==17
    populate_nav(parts,chaps,{})
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(args.edge) if args.edge.exists() else None,headless=True)
        page = browser.new_page()
        body, starts, positions = render(page,parts)
        for _ in range(3):
            numbers={k:v+len(old) for k,v in starts.items()}
            populate_nav(parts,chaps,numbers)
            body.close()
            body, fresh, positions=render(page,parts)
            if fresh==starts: break
            starts=fresh
        else: raise ValueError("Contents pagination did not settle")
        browser.close()
    result = fitz.open(args.atlas)
    result.insert_pdf(body, links=True)
    numbers["atlas"] = 1
    positions["atlas"] = 0
    straightened = 0
    for i in range(len(old),len(result)):
        page=result[i]
        for link in page.get_links():
            if link.get("uri","").startswith(BASE):
                target=link["uri"][len(BASE):].rstrip("/")
                dest={"kind":fitz.LINK_GOTO,"from":link["from"],"page":numbers[target]-1,"to":fitz.Point(0,positions[target])}
                page.delete_link(link)
                page.insert_link(dest)
                straightened+=1
        w,h=page.rect.width,page.rect.height
        page.draw_line(fitz.Point(48,h-33),fitz.Point(w-48,h-33),color=(.70,.79,.77),width=.45)
        page.insert_text((48,h-21),"FPGA, SoC, Embedded Linux",fontname="helv",fontsize=7,color=(.22,.38,.40))
        page.insert_text((w-92,h-21),f"{i+1} / {len(result)}",fontname="helv",fontsize=7.8,color=(.12,.32,.34))
    toc=[[1,"Атлас загрузки и Device Tree",1]]+[[2,t,n,info] for _,t,n,info in old.get_toc(simple=False)]
    for p in parts:
        if p.key=="p1": toc.append([1,"Четыре сквозных проекта",numbers[p.key]])
        if p.key==("reading" if any(x.key=="reading" for x in parts) else "library"): toc.append([1,"Литература и приложения",numbers[p.key]])
        dest={"kind":fitz.LINK_GOTO,"page":numbers[p.key]-1,"to":fitz.Point(0,positions[p.key]),"zoom":0}
        toc.append([p.level,p.title,numbers[p.key],dest])
    result.set_toc(toc)
    result.set_metadata(dict(title="Книжка по практике · FPGA, SoC и Embedded Linux",subject="Атлас загрузки и Device Tree, 59 глав и 4 проекта"))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    # Keeping the temporary PDF on the output volume makes replacement atomic
    # even when this script is launched from a different disk.
    with tempfile.TemporaryDirectory(dir=args.output.parent, prefix=".soc-course-") as tmpdir:
        tmp=Path(tmpdir)/"course.pdf"
        result.save(tmp,garbage=4,deflate=True)
        result.close()
        validate(tmp,old,parts,numbers,positions)
        os.replace(tmp,args.output)
    print(f"{straightened} internal links rebound; {args.output} ({args.output.stat().st_size:,} bytes)",flush=True)
    body.close()
    old.close()


if __name__=="__main__":
    main()
