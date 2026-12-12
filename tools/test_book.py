"""Exercise each local chapter in a fresh browser context, without changing user progress."""

from pathlib import Path
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "docs" / "book.html"
CATALOG = ROOT / "docs" / "labs.html"
WORKBENCH = ROOT / "theory" / "soc-linux" / "workbench.html"

# Independent examples from the text. A control can change the display even
# when the underlying calculation is wrong, so check the values as well.
def check_examples(page):
    def model(key, *args):
        return page.evaluate("([key,args]) => workshops[key][3](...args)", [key, args])

    for index, total in [(0, 6144), (6, 1104)]:
        assert str(total) in model("S02", index)["value"]
    assert model("S14", 16)["items"] == [16]
    assert model("S24", 1, 0, False)["items"] == [["Адрес шины", "0x41200000"], ["Размер", "0x1000"]]
    for priority in (False, True):
        for enabled in (False, True):
            events, clear, pending, irq = [bits for _, bits in model("S31", 5, priority, enabled)["items"]]
            assert sum(events) == 2 and clear[4] == 1
            assert pending == [0, 1, 1, 1] + [int(priority)] * 4
            assert irq == (pending if enabled else [0] * 8)
    assert model("S38", 2)["items"][0][1] == 512
    for pause in range(6):
        valid, ready, last, accepted = [bits for _, bits in model("F02", pause)["items"]]
        assert sum(accepted) == 3 and sum(last) == pause + 1
        assert [i+1 for i, bit in enumerate(accepted) if bit] == [1, 2, 3 + pause]
        assert all(t == (v and r) for t, v, r in zip(accepted, valid, ready))
    for bit in (0, 1):
        assert model("F03", bit, 1)["items"] == [0, 1 - 2*bit]
    for sample, expected in [(-15, 1), (-14, 0), (-13, 0)]:
        assert model("F04", sample)["value"].endswith("бит " + str(expected))
    assert model("F11", 2, 9)["items"] == [8, 1]
    for pair, bits in enumerate(["00", "01", "11", "10"]):
        x = -1 if bits[1] == "1" else 1
        y = -1 if bits[0] == "1" else 1
        assert model("F13", pair)["value"] == f"{bits} → ({x}; {y})"
    for angle in (-90, 27, 180):
        assert model("F14", angle, True)["value"].endswith("· 0°")
        assert model("F14", angle, False)["value"].endswith(f"· {angle}°")
    gray = ["00", "01", "11", "10"]
    for i, x in enumerate([-3, -1, 1, 3]):
        for j, y in enumerate([-3, -1, 1, 3]):
            bits = gray[i] + gray[j]
            assert model("F15", i, j)["value"] == f"{bits} → ({x}; {y})"
            assert model("F16", x, y)["value"].startswith("Метка " + bits)
    assert "0111" in model("F16", -0.4, 1.8)["value"]
    assert "0110" in model("F16", -0.4, 2)["value"]
    assert model("F17", 0, 1)["value"].endswith("· 0 %")
    assert model("F17", 0.5, 0)["value"].endswith("· 0 %")
    assert not model("F17", 0.5, 1)["value"].endswith("· 0 %")
    for guard in range(5):
        for delay in range(5):
            assert model("F18", guard, delay)["value"].endswith("позиций " + str(max(0, delay-guard)))


# Use the actual shuffled radio inputs, not a second implementation of grading.
EXERCISE = """offline => {
  const expect = (ok, message) => { if (!ok) throw Error(location.hash + " " + message); };
  for (const [id, rows] of Object.entries(questions)) {
    history.replaceState(null, "", "#" + (offline ? "lesson-" : "") + id);
    if (offline) route();
    else renderChapter();
    const lab = document.querySelector(".lab");
    const quiz = document.querySelector(".knowledge");
    expect(lab && quiz, "missing lab or quiz");
    expect(document.querySelectorAll(".lab").length === 1, "duplicate lab");
    if (!offline) {
      expect(reading.every(s => s.track === current.track), "other course in contents");
      expect(!saved.has(id), "unexpected completion");
    }
    const before = lab.innerText;
    const control = lab.querySelector("input,select");
    if (control.type === "checkbox") control.click();
    else {
      if (control.tagName === "SELECT") control.selectedIndex = (control.selectedIndex+1) % control.options.length;
      else control.value = control.value === control.max ? control.min : control.max;
      control.dispatchEvent(new Event("input"));
      control.dispatchEvent(new Event("change"));
    }
    lab.querySelector(".clock")?.click();
    expect(lab.innerText !== before, "controls have no effect");
    expect(!/NaN|undefined|Infinity/.test(lab.innerText), "invalid number");
    lab.querySelector(".reset")?.click();
    for (const full of [false, true]) {
      const button = quiz.querySelector("form button");
      expect(button.disabled && !quiz.querySelector(":checked"), "premature submission");
      quiz.querySelectorAll("fieldset").forEach((group, i) => {
        const index = (rows[i].correct + (full || i===1 ? 0 : 1)) % 3;
        group.querySelector('input[value="' + index + '"]').click();
        if (i < 2) expect(button.disabled, "incomplete attempt");
      });
      button.click();
      expect(quiz.querySelectorAll(".reason").length === 3, "missing explanations");
      expect(quiz.querySelectorAll("label.incorrect").length === (full ? 0 : 2), "wrong feedback");
      expect(quiz.querySelectorAll("input:disabled").length === 9, "unlocked attempt");
      const row = scores.get(id);
      expect(row.last === (full ? 3 : 1) && row.attempts === (full ? 2 : 1), "wrong score");
      expect(document.documentElement.scrollWidth <= innerWidth+1, "horizontal overflow");
      if (!full) quiz.querySelector(".quiz-feedback .grade").click();
    }
    if (!offline) expect(!saved.has(id), "grading changed reading progress");
  }
  return Object.keys(questions).length;
}"""


def check_catalog(page):
    count = page.evaluate("""() => {
      const tiles = [...document.querySelectorAll(".tiles a")].map(a => a.hash.slice(1));
      const expected = Object.keys(labs);
      if (new Set(tiles).size !== expected.length || tiles.length !== expected.length)
        throw Error("Duplicate or missing tiles");
      for (const id of expected) {
        history.replaceState(null, "", "#" + id);
        render();
        if (!tiles.includes(id) || !article.innerText.trim() || get("lesson").hidden ||
            get("route").hash !== "#" + id || active.id !== id)
          throw Error("Cannot open " + id);
        if (document.documentElement.scrollWidth > innerWidth + 1)
          throw Error("Horizontal overflow in " + id);
        for (const a of article.querySelectorAll("a[href^='#']")) {
          if (!expected.includes(a.hash.slice(1))) throw Error("Missing " + a.hash + " in " + id);
        }
      }
      history.replaceState(null, "", location.pathname);
      render();
      return tiles.length;
    }""")
    page.locator("#find").fill("no-such-lab")
    assert page.locator("#empty").is_visible()
    page.locator("#find").fill("еммс")
    assert page.locator("#empty").is_hidden()
    page.locator('.tiles a[href="#L14"]').click()
    page.locator("#complete").click()
    page.reload()
    assert page.locator("#complete").get_attribute("aria-pressed") == "true"
    print(f"PASS catalog at {page.viewport_size['width']}px: {count} tasks, search, progress")


def exercise(browser, path, width):
    context = browser.new_context(viewport={"width": width, "height": 900})
    try:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(path.as_uri())
        if path == CATALOG:
            check_catalog(page)
            assert not errors, errors
            return
        if path == READER:
            check_examples(page)
        count = page.evaluate(EXERCISE, path == WORKBENCH)
        page.reload()
        if errors or not page.evaluate("Object.keys(questions).every(id => scores.get(id).best === 3)"):
            raise AssertionError(errors or "Scores lost on reload")
        print(f"PASS {path.name} at {width}px: {count} models, {2*count} graded attempts")
    finally:
        context.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        edge = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
        with pw.chromium.launch(executable_path=str(edge) if edge.exists() else None, headless=True) as browser:
            for file in (CATALOG, READER, WORKBENCH):
                for size in (390, 1280):
                    exercise(browser, file, size)
