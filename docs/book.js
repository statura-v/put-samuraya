"use strict";

const element = id => document.getElementById(id);
const progressKey = "rtl-bpsk.practice.progress.v1";
const sequence = phases.flatMap(p => p.steps);
const allChapters = sequence.filter(step => Object.hasOwn(chapters, step.id));
const tracks = new Map(phases.filter(p => p.track !== "extra").map(p => [p.track,p.label]));
let reading = [];
let activeTrack;
const links = new Map();
const compact = matchMedia("(max-width: 900px)");
const contents = element("contents");
const localFile = location.protocol === "file:";
const article = element("article");
const zoom = element("zoom");
let current;
let saved = new Set();

function readProgress() {
  try {
    const ids = JSON.parse(localStorage.getItem(progressKey) || "[]");
    if (Array.isArray(ids)) saved = new Set(ids);
  } catch {
    element("notice").textContent = "Отметки доступны до закрытия страницы.";
  }
}

function showProgress() {
  let perfect = 0, finished = 0;
  for (const [id, link] of links) {
    link.classList.toggle("read", saved.has(id));
    link.querySelector("span").textContent = saved.has(id) ? "✓" : String(link.dataset.step).padStart(2, "0");
    const row = scores.get(id);
    if (row.best === 3) perfect++;
    if (saved.has(id)) finished++;
    link.querySelector(".mark-score").textContent = row.attempts ? "Тест · " + row.best + "/3" : "";
  }
  element("mastery").textContent = "Прочитано " + finished + "/" + reading.length +
    " · Тесты на 3/3 — " + perfect + " из " + reading.length;
  const row = scores.get(current.id);
  element("last-score").textContent = row.attempts ? "Лучший результат " + row.best + "/3" : "3 вопроса";
  element("complete").textContent = saved.has(current.id) ? "✓ Прочитано · снять отметку" : "Глава прочитана";
  element("complete").setAttribute("aria-pressed", String(saved.has(current.id)));
}

function makeContents() {
  links.clear();
  element("list").replaceChildren();
  element("track").value = activeTrack;
  const guides = {
    zynq: ["labs.html","18 лабораторных Zynq-7100 →"],
    dsp: ["labs.html#qpsk","Задачи QPSK, QAM и OFDM →"],
    cpu: ["labs.html#c-bits","Практикум на C →"]
  };
  const [url,label] = guides[activeTrack];
  element("board-guide").href = url;
  element("board-guide").textContent = label;
  element("board-guide").hidden = false;
  element("toc-label").textContent = "Оглавление направления";
  for (const [index, phase] of phases.filter(p => p.track === activeTrack).entries()) {
    const lessons = phase.steps.filter(s => Object.hasOwn(chapters, s.id));
    if (!lessons.length) continue;
    const group = document.createElement("section");
    const title = document.createElement("h3");
    title.textContent = String(index + 1).padStart(2, "0") + " · " + phase.title;
    group.append(title);
    for (const lesson of lessons) {
      const link = document.createElement("a");
      link.href = "#" + lesson.id;
      link.dataset.step = lesson.number;
      link.innerHTML = "<span></span><span></span>";
      link.lastElementChild.textContent = lesson.name;
      const score = document.createElement("small");
      score.className = "mark-score";
      link.lastElementChild.append(score);
      link.addEventListener("click", () => { if (compact.matches) contents.open = false; });
      links.set(lesson.id, link);
      group.append(link);
    }
    element("list").append(group);
  }
  element("find").oninput = () => {
    const value = element("find").value.toLowerCase().trim();
    for (const group of element("list").children) {
      let count = 0;
      for (const link of group.querySelectorAll("a")) {
        const label = group.querySelector("h3").textContent + " " + link.textContent + " " + link.hash;
        link.hidden = !label.toLowerCase().includes(value);
        if (!link.hidden) count++;
      }
      group.hidden = !count;
    }
  };
}

function prepareFigures() {
  for (const image of article.querySelectorAll("figure img")) {
    const button = document.createElement("button");
    button.setAttribute("aria-label", "Увеличить. " + image.alt);
    image.replaceWith(button);
    button.append(image);
    button.onclick = () => {
      element("image").src = image.src;
      element("image").alt = image.alt;
      zoom.showModal();
      zoom.querySelector("div").scrollLeft = 0;
    };
  }
  for (const p of article.querySelectorAll("p")) {
    if (/^(Перед чтением|Практика|Опыт|Вопрос|Проверь понимание|Самостоятельная проверка)\./.test(p.textContent)) {
      p.classList.add("note");
      if (/^(Вопрос|Проверь понимание|Самостоятельная проверка)/.test(p.textContent)) p.classList.add("question");
    }
  }
}

function turn(id, step, prefix) {
  const link = element(id);
  link.hidden = !step;
  if (!step) return;
  link.href = "#" + step.id;
  link.textContent = prefix + step.name;
}

function prepareGlossary() {
  const box = element("glossary");
  const list = box.querySelector("dl");
  const text = article.textContent;
  list.replaceChildren();
  for (const [term, definition] of Object.entries(glossary)) {
    if (!new RegExp("(^|[^A-Za-z0-9_])" + term + "(?![A-Za-z0-9_])").test(text)) continue;
    const name = document.createElement("dt");
    const description = document.createElement("dd");
    name.textContent = term;
    description.textContent = definition;
    list.append(name, description);
  }
  box.open = false;
  box.hidden = !list.children.length;
}

function renderChapter() {
  const [id, section] = location.hash.slice(1).split("/");
  current = allChapters.find(s => s.id === id) || allChapters.find(s => s.track === id) || allChapters[0];
  if (current.track !== activeTrack) {
    activeTrack = current.track;
    reading = allChapters.filter(s => s.track === activeTrack);
    makeContents();
  }
  const index = reading.indexOf(current);
  const next = sequence.find(s => s.track === activeTrack && s.number === current.number + 1);
  element("heading").textContent = current.name;
  element("eyebrow").textContent = tracks.get(activeTrack) +
    "  /  Глава " + (index + 1) + " из " + reading.length + "  ·  Шаг " + current.number;
  document.title = current.name + " · Книжка по практике";
  article.innerHTML = chapters[current.id];
  prepareGlossary();
  if (localFile) {
    for (const a of article.querySelectorAll("a")) {
      const base = "https://github.com/statura-v/put-samuraya/blob/main/";
      if (!a.href.startsWith(base)) continue;
      const path = decodeURI(a.href.slice(base.length));
      const match = sequence.find(s => s.doc === path);
      if (match && path.includes(".md")) a.href = "../theory/soc-linux/workbench.html#lesson-" + match.id;
      else a.href = "../" + path;
    }
  }
  prepareFigures();
  insertLab(current.id, article);
  element("self-check").replaceChildren();
  const quiz = addKnowledgeCheck(current.id, element("self-check"));
  element("to-lab").onclick = () => article.querySelector(".lab").scrollIntoView({block:"start"});
  element("to-quiz").onclick = () => quiz.scrollIntoView({block:"start"});
  const route = "index.html#" + current.id;
  element("map").href = element("road").href = route;
  turn("back", reading[index - 1], "← ");
  turn("forward", reading[index + 1], "Читать дальше → ");
  const practice = element("practice");
  practice.hidden = !next || next === reading[index + 1];
  if (!practice.hidden) {
    practice.href = "index.html#" + next.id;
    practice.textContent = "По карте дальше · " + next.name + " →";
  }
  element("find").value = "";
  element("find").oninput();
  for (const [slug, link] of links) {
    if (slug === current.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  if (compact.matches) contents.open = false;
  else {
    contents.open = true;
    const aside = document.querySelector("aside");
    const link = links.get(current.id);
    aside.scrollTop = Math.max(0, link.offsetTop - aside.clientHeight / 3);
  }
  if (zoom.open) zoom.close();
  readProgress();
  showProgress();
  window.scrollTo(0, 0);
  element("heading").focus({preventScroll:true});
  if (section === "lab" || section === "quiz") {
    const target = section === "quiz" ? quiz : article.querySelector(".lab");
    requestAnimationFrame(() => { if (target.isConnected) target.scrollIntoView({block:"start"}); });
  }
  position();
}

function position() {
  const range = document.documentElement.scrollHeight - innerHeight;
  element("position").style.width = (range > 0 ? 100 * scrollY / range : 0) + "%";
}

element("complete").onclick = () => {
  readProgress();
  if (saved.has(current.id)) saved.delete(current.id);
  else saved.add(current.id);
  try {
    localStorage.setItem(progressKey, JSON.stringify([...saved]));
    element("notice").textContent = "Отметка обновлена на карте обучения.";
  } catch {
    element("notice").textContent = "Хранилище недоступно. Отметка действует до перезагрузки.";
  }
  showProgress();
};
element("close").onclick = () => zoom.close();
zoom.addEventListener("click", event => { if (event.target === zoom) zoom.close(); });
let font = 0;
element("sizing").onclick = () => {
  font = (font + 1) % 3;
  document.documentElement.style.setProperty("--size", ["19px", "22px", "17px"][font]);
  position();
};
if (localFile) element("pdf").href = "../theory/soc-linux/materials/rk3568-zynq-boot-guide.pdf";
for (const [key,label] of tracks) element("track").add(new Option(label,key));
element("track").onchange = () => {
  const list = allChapters.filter(s => s.track === element("track").value);
  location.hash = (list.find(s => !saved.has(s.id)) || list[0]).id;
};
window.addEventListener("practice-score", showProgress);
window.addEventListener("scroll", position, {passive:true});
window.addEventListener("resize", position);
compact.addEventListener("change", () => { contents.open = !compact.matches; });
window.addEventListener("storage", () => { readProgress(); showProgress(); });
window.addEventListener("hashchange", () => {
  element("notice").textContent = "";
  renderChapter();
});
renderChapter();
