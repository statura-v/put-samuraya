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
    for offset in range(11):
        for unpack, size in [(False, 5), (True, 9)]:
            overlap = len(set(range(size)) & {offset, offset + 1})
            assert model("S05", offset, unpack)["value"] == f"Пересечение · {overlap} МиБ"
    # boot/default tests files in order, independently of the early boot medium.
    for mask in range(8):
        available = [bool(mask & bit) for bit in (1, 2, 4)]
        for pbl in (0, 1):
            boot = model("S06", pbl, *available, 0)
            data = dict(boot["items"])
            assert data["Метка PBL"] == ("eMMC" if pbl else "SD")
            if mask == 0:
                assert data["Корень /"] == "Не смонтирован"
                continue
            first = available.index(True)
            assert data["Файл ядра"] == ["SD · Image.gz", "SD · vmlinuz", "eMMC · Image.gz"][first]
            assert data["Корень /"] == ["SD", "SD", "eMMC"][first]
            changed = model("S06", pbl, *available, 2)
            assert dict(changed["items"])["Корень /"] == "eMMC"
    for a, w, ready in [(1, 5, 1), (5, 1, 8), (2, 2, 3)]:
        rows = dict(model("S08", a, w, ready)["items"])
        taken = [i+1 for i,(v,r) in enumerate(zip(rows["BVALID"], rows["BREADY"])) if v and r]
        assert taken == [max(a+1, w+1, ready)]
    assert model("S14", 16)["items"] == [16]
    for writes in range(7):
        for reserve in (False, True):
            row = dict(model("S23", writes, 0, reserve)["items"])
            accepted = min(writes, 3 if reserve else 4)
            assert row["Запись"] == (2+accepted) % 4
            assert row["Полных оборотов записи"] == int(accepted == 4)
    assert model("S24", 1, 0, False)["items"] == [["Адрес шины", "0x41200000"], ["Размер", "0x1000"]]
    for batch, count in [(1, 6), (2, 3), (4, 2), (6, 1)]:
        uio = model("S27", 6, batch)
        assert dict(uio["items"])["Уведомления"] == count
        assert uio["value"].endswith(str(124+count))
    assert "124 → 125 → 126 → 127" in model("S27", 6, 2)["note"]
    for mode, record in enumerate(["Нет нового", "№17", "№19", "Нет нового"]):
        assert dict(model("S30", mode)["items"])["B"] == record
    for second in (5, 6, 7):
        for priority in (False, True):
            for enabled in (False, True):
                result = model("S31", second, priority, enabled)
                events, clear, pending, irq = [bits for _, bits in result["items"]]
                assert sum(events) == 2 and events[second-1] and clear[5] == 1
                tail = {5: [0]*3, 6: [int(priority)]*3, 7: [0,1,1]}
                assert pending == [0,1,1,1,1] + tail[second]
                assert irq == (pending if enabled else [0] * 8)
    for step, value in enumerate(["17", "Запрещено", "Ещё рано", "Ещё рано", "42"]):
        assert dict(model("S35", step)["items"])["Чтение CPU"] == value
    assert dict(model("S35", 2)["items"])["DDR"] == "Неизвестно"
    for mode, count in enumerate([4,3,2]):
        data = dict(model("S36", 4, mode, False)["items"])
        assert data["Результат map"] == count and data["Число для unmap"] == 4
    assert dict(model("S36", 4, 1, True)["items"])["Число для unmap"] == "Нет вызова"
    assert model("S38", 2)["items"][0][1] == 512
    assert model("S38", 4.75)["value"] == "Не поместится 16 КиБ"
    assert model("S45", 5, 0)["value"].endswith("нет · LED горит")
    assert model("S45", 0, 5)["value"].endswith("нет · LED погашен")
    for pause in range(6):
        valid, ready, last, accepted = [bits for _, bits in model("F02", pause)["items"]]
        assert sum(accepted) == 3 and sum(last) == pause + 1
        assert [i+1 for i, bit in enumerate(accepted) if bit] == [1, 2, 3 + pause]
        assert all(t == (v and r) for t, v, r in zip(accepted, valid, ready))
    for bit in (0, 1):
        assert model("F03", bit, 1)["items"] == [0, 1 - 2*bit]
    for sample, expected in [(-15, 1), (-14, 0), (-13, 0)]:
        assert model("F04", sample)["value"].endswith("бит " + str(expected))
    for tone, alias in [(4, -4), (7, -1), (8, 0), (9, 1), (12, -4)]:
        assert model("F11", 2, tone)["items"] == [8, alias]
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
        const links = [...get("prepare").querySelectorAll("a")];
        const expectedLinks = active.needs.concat(active.background);
        if (expectedLinks.some(id => !links.some(a => a.hash === "#"+id)))
          throw Error("Incorrect reading list in " + id);
        if (board.includes(active) && id!=="L07" && !get("prepare").querySelector("button"))
          throw Error("Missing model shortcut in " + id);
        if (active.command && get("prepare").querySelector("code")?.textContent !== active.command)
          throw Error("Command missing in " + id);
        if (document.documentElement.scrollWidth > innerWidth + 1)
          throw Error("Horizontal overflow in " + id);
        for (const a of article.querySelectorAll("a[href^='#']")) {
          if (!expected.includes(a.hash.slice(1))) throw Error("Missing " + a.hash + " in " + id);
        }
      }
      const expectedBoard = "Z00 L01 Z02 L14 Z01 L02 L03 L04 L05 L06 L07 L08 L09 L10 L11 L12 L13 L15 L16 L17 L18";
      if (board.map(s=>s.id).join(" ") !== expectedBoard)
        throw Error("Check the order against the board handbook");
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
