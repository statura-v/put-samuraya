"""Headless offline regression tests for the two introductory hardware routes."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
URL = (DOCS / "tracks.html").as_uri()
EDGE = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")


def check_numbers(page):
    """Recalculate the numerical exercises without consulting the answer key."""
    samples = [1, 0, 1, 0, 0, 0, 0, 1, 1, 1]
    pressed = next(i for i in range(3, len(samples)+1) if samples[i-3:i] == [0]*3)
    embedded = [
        260 % 256, (1 << 5) | (1 << 1), 9-3, int.from_bytes(bytes([2, 1]), "little"),
        pressed, (4-250) % 256, 115200 // (1+8+1), 16-27 % 16,
        0b1111 & ~0b0100, 16-1, 6-4, len(range(0, 23, 5)),
        (2+1)*4, 64-4, 4*1024, (1-254-1) % 256,
    ]
    rtl = [
        2**4, 2, (16).bit_length(), sum(v & r for v, r in zip([1,1,0,1], [0,1,1,1])),
        (5-1).bit_length(), sum([0,0,1,1]), 3+5-6, 12-9,
        8-11, 100_000_000 // 1_000_000, sum(2 <= t < 7 for t in (0,10,20)), sum([1,2,1])*255,
        len(["AW", "W", "B"]), 2*4+1, 1024-256, 32//8 * 100//2,
    ]
    for name, answers in (("embedded", embedded), ("rtl", rtl)):
        assert page.evaluate("name => tracks[name].lessons.map(row => row[6])", name) == answers


def check_signals(page):
    """Compare every eight-cycle READY pattern with the first three ready edges."""
    traces = page.evaluate("""() => {
        const buttons = Array.from(document.querySelectorAll('#model button'));
        const traces = [];
        for (let mask = 0; mask < 256; mask++) {
            buttons.forEach((button, i) => {
                if (Number(button.textContent) !== ((mask >> i) & 1)) button.click();
            });
            traces.push(Object.fromEntries(Array.from(document.querySelectorAll('#signals .row'),
                row => [row.firstElementChild.textContent,
                        Array.from(row.querySelectorAll('b'), b => b.textContent).join('')])));
        }
        return traces;
    }""")
    for mask, trace in enumerate(traces):
        accepted = [i for i in range(8) if mask & (1 << i)][:3]
        words = "".join("ABC·"[sum(edge < i for edge in accepted)] for i in range(8))
        assert trace["Слово"] == words, mask
        assert trace["VALID"] == "".join("0" if c == "·" else "1" for c in words), mask
        assert trace["TLAST"] == "".join("1" if c == "C" else "0" for c in words), mask
        assert trace["Принято"] == "".join("✓" if i in accepted else "·" for i in range(8)), mask


def check(browser, width):
    context = browser.new_context(viewport={"width": width, "height": 900}, offline=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(5000)
    page.goto(URL + "#embedded")
    check_numbers(page)
    assert page.evaluate("window.scrollY") == 0
    page.click('[data-id="4"]')
    assert page.inner_text("#result").startswith("73 ")
    page.click("#restart")
    assert page.inner_text("#result").startswith("65 ")
    page.click("#tab-rtl")
    page.wait_for_selector("#model[data-kind=rtl]")
    page.click('[data-id="2"]')
    page.click('[data-id="3"]')
    assert page.inner_text("#result").endswith("такте 5")
    for pos in range(8):
        if pos not in (2, 3):
            page.click(f'[data-id="{pos}"]')
    assert "0 из 3" in page.inner_text("#result")
    page.click("#restart")
    assert page.inner_text("#result").endswith("такте 3")
    check_signals(page)
    chapters = (DOCS / "chapters.js").read_text(encoding="utf-8")
    practicals = (DOCS / "labs.js").read_text(encoding="utf-8")
    for name in ("embedded", "rtl"):
        lessons = page.evaluate("name => tracks[name].lessons", name)
        assert len(lessons) == 16
        for num, data in enumerate(lessons, 1):
            page.goto(f"{URL}#{name}/{num}")
            page.wait_for_function("title => document.querySelector('#lesson h2').textContent === title", arg=data[0])
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, name, num)
            assert f'"{data[9]}"' in chapters, data[9]
            if len(data) == 11 and data[10] != "local":
                assert f'"{data[10]}"' in practicals, data[10]
            page.fill("#number", str(data[6] + 1))
            page.press("#number", "Enter")
            assert "Пока" in page.inner_text("#feedback")
            page.fill("#number", str(data[6]))
            page.press("#number", "Enter")
            assert "Верно" in page.inner_text("#feedback")
        page.fill("#note", name)
        page.check("#finished")
        assert page.inner_text("#counter") == "1 из 16"
    page.reload()
    assert page.input_value("#note") == "rtl"
    assert page.is_checked("#finished")
    with page.expect_download() as downloaded:
        page.click("#export")
    journal = downloaded.value.path()
    assert len(json.loads(journal.read_text(encoding="utf-8"))["records"]) == 32
    page.uncheck("#finished")
    page.once("dialog", lambda dialog: dialog.accept())
    page.set_input_files("#file", journal)
    page.wait_for_function("document.getElementById('finished').checked")
    page.set_input_files("#file", {"name":"bad.json", "mimeType":"application/json", "buffer": b"{}"})
    page.wait_for_function("document.getElementById('notice').textContent.includes('Не удалось')")
    assert page.is_checked("#finished")
    assert not errors, errors
    context.close()
    print(f"PASS {width}px: 32 weeks, 64 answers, byte model, 256 READY traces, local journal and JSON.")


if __name__ == "__main__":
    with sync_playwright() as pw:
        with pw.chromium.launch(executable_path=str(EDGE) if EDGE.exists() else None, headless=True) as browser:
            for size in (360, 1280):
                check(browser, size)
