"use strict";

const byId = id => document.getElementById(id);
const local = location.protocol === "file:";
const github = "https://github.com/statura-v/put-samuraya/blob/main/";
const course = "../theory/soc-linux/workbench.html#";
const steps = phases.flatMap(phase => phase.steps);
const lookup = new Map(steps.map(step => [step.id, step]));
const key = "rtl-bpsk.practice.progress.v1";
const detail = byId("detail");
const search = byId("search");
const smallScreen = matchMedia("(max-width: 920px)");
const buttons = new Map();
const sections = new Map();
const done = new Set();
let current;

function storageNotice() {
  byId("storage").textContent = "Хранилище недоступно. Отметки действуют до закрытия страницы.";
}

try {
  const saved = JSON.parse(localStorage.getItem(key) || "[]");
  if (Array.isArray(saved)) {
    for (const id of saved) if (lookup.has(id)) done.add(id);
  }
} catch {
  storageNotice();
}

function save() {
  try {
    localStorage.setItem(key, JSON.stringify([...done]));
  } catch {
    storageNotice();
  }
  refresh();
}

function refresh() {
  byId("counter").textContent = "Пройдено " + done.size + " из " + steps.length;
  byId("meter").max = steps.length;
  byId("meter").value = done.size;
  byId("clear").hidden = !done.size;
  byId("resume").textContent = done.size === steps.length ? "К началу ↑" : "Продолжить →";
  for (const [phase, section] of sections) {
    const count = phase.steps.filter(step => done.has(step.id)).length;
    section.querySelector("small").textContent = count + "/" + phase.steps.length;
    section.classList.toggle("finished", count === phase.steps.length);
  }
  for (const step of steps) {
    const button = buttons.get(step.id);
    button.classList.toggle("complete", done.has(step.id));
    button.setAttribute("aria-current", current === step ? "step" : "false");
    button.setAttribute("aria-label", step.number + ". " + step.name + (done.has(step.id) ? ", пройдено" : ""));
  }
  const complete = done.has(current.id);
  byId("done").setAttribute("aria-pressed", String(complete));
  byId("done").textContent = complete ? "✓ Пройдено · снять отметку" : "Отметить шаг пройденным";
  byId("prev").disabled = current.number === 1;
  byId("next").disabled = current.number === steps.length;
}

function linkFor(step) {
  if (/^[SF]\d{2}$/.test(step.id)) return "book.html#" + step.id;
  if (!local) return github + step.doc;
  if (!step.doc.includes(".md")) return "../" + step.doc;
  return course + "lesson-" + step.id;
}

function select(step, open = true) {
  current = step;
  const isChapter = step.kind === "Глава SoC";
  byId("category").textContent = "Шаг " + step.number + " · " + step.kind;
  byId("title").textContent = step.name;
  byId("requirements").hidden = !step.needs.length;
  byId("needs").replaceChildren();
  for (const id of step.needs) {
    const prereq = lookup.get(id);
    const button = document.createElement("button");
    button.textContent = prereq.number + ". " + prereq.name;
    button.addEventListener("click", () => navigate(prereq));
    byId("needs").append(button);
  }
  byId("goal").textContent = step.goal;
  byId("test").hidden = !step.command;
  byId("command").textContent = step.command;
  byId("copy-status").textContent = "";
  byId("criterion").textContent = isChapter ? "Вопрос для самопроверки" : "Критерий готовности";
  byId("result").textContent = step.result;
  byId("statement").textContent = isChapter || step.kind === "Основы" ? "Читать главу ↗" :
    step.kind === "Разбор примера" ? "Открыть пример ↗" : "Открыть задание ↗";
  byId("statement").href = linkFor(step);
  refresh();
  if (smallScreen.matches) {
    if (open && !detail.open) detail.showModal();
  } else {
    detail.open = true;
  }
  detail.scrollTop = 0;
}

function navigate(step, clearSearch = true) {
  if (!step) return;
  if (clearSearch && search.value) {
    search.value = "";
    filter();
  }
  const button = buttons.get(step.id);
  button.closest("details").open = true;
  history.replaceState(null, "", "#" + step.id);
  select(step);
  if (!smallScreen.matches) button.scrollIntoView({block: "nearest"});
}

for (const [index, phase] of phases.entries()) {
  const section = document.createElement("details");
  section.className = "phase";
  section.innerHTML = '<summary><span></span><span></span><small></small></summary><p class="target"></p><div class="nodes"></div>';
  const labels = section.querySelectorAll("summary span");
  labels[0].textContent = String(index + 1).padStart(2, "0");
  labels[1].textContent = phase.title;
  section.querySelector(".target").textContent = phase.target;
  sections.set(phase, section);
  for (const step of phase.steps) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "node";
    button.setAttribute("aria-controls", "detail");
    button.innerHTML = '<span class="number"></span><span class="name"></span><span class="mark" aria-hidden="true"></span>';
    button.querySelector(".number").textContent = String(step.number).padStart(2, "0");
    button.querySelector(".name").textContent = step.name;
    button.addEventListener("click", () => navigate(step, false));
    buttons.set(step.id, button);
    section.querySelector(".nodes").append(button);
  }
  byId("route").append(section);
}

function filter() {
  const query = search.value.trim().toLowerCase();
  let total = 0;
  for (const [phase, section] of sections) {
    let count = 0;
    for (const step of phase.steps) {
      const match = /^\d+$/.test(query) ? Number(query) === step.number :
        [phase.title, step.id, step.name, step.kind, step.goal].join(" ").toLowerCase().includes(query);
      buttons.get(step.id).hidden = !match;
      if (match) count++;
    }
    section.hidden = !count;
    section.open = query ? count > 0 : phase.steps.includes(current);
    total += count;
  }
  byId("matches").hidden = !query;
  byId("matches").textContent = total ? "Найдено шагов — " + total : "Ничего не найдено. Попробуйте другое название.";
}

search.addEventListener("input", filter);
byId("prev").onclick = () => navigate(steps[current.number - 2]);
byId("next").onclick = () => navigate(steps[current.number]);
byId("resume").onclick = () => navigate(steps.find(s => !done.has(s.id)) || steps[0]);
byId("done").onclick = () => {
  if (done.has(current.id)) done.delete(current.id);
  else done.add(current.id);
  save();
};
byId("clear").onclick = () => {
  if (!confirm("Снять все отметки на этой карте?")) return;
  done.clear();
  save();
};
byId("copy").onclick = async () => {
  const step = current;
  try {
    await navigator.clipboard.writeText(step.command);
    if (current === step) byId("copy-status").textContent = "Команда скопирована";
  } catch {
    if (current !== step) return;
    const range = document.createRange();
    range.selectNodeContents(byId("command"));
    const selection = getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    byId("copy-status").textContent = "Команда выделена. Скопируйте её вручную.";
  }
};

byId("close").onclick = () => detail.close();
detail.addEventListener("close", () => {
  if (smallScreen.matches) buttons.get(current.id).scrollIntoView({block: "nearest"});
});
smallScreen.addEventListener("change", () => {
  detail.close();
  select(current, false);
});
if (local) {
  byId("guide").href = course + "roadmap";
  byId("course").href = course + "home";
}
function route() {
  const requested = lookup.get(location.hash.slice(1));
  const step = requested || steps.find(s => !done.has(s.id)) || steps[0];
  select(step, Boolean(requested));
  search.value = "";
  filter();
  if (step.number > 4) buttons.get(step.id).scrollIntoView({block: "nearest"});
}
window.addEventListener("storage", event => {
  if (event.key !== key) return;
  try {
    const ids = JSON.parse(event.newValue || "[]");
    if (Array.isArray(ids)) {
      done.clear();
      for (const id of ids) if (lookup.has(id)) done.add(id);
      refresh();
    }
  } catch {
    storageNotice();
  }
});
window.addEventListener("hashchange", route);
route();
