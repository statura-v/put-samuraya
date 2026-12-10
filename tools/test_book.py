"""Exercise each local chapter in a fresh browser context, without changing user progress."""

from pathlib import Path
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "docs" / "book.html"
WORKBENCH = ROOT / "theory" / "soc-linux" / "workbench.html"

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


def exercise(browser, path, width):
    context = browser.new_context(viewport={"width": width, "height": 900})
    try:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(path.as_uri())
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
            for file in (READER, WORKBENCH):
                for size in (390, 1280):
                    exercise(browser, file, size)
