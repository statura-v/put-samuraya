"use strict";

const byId = id => document.getElementById(id);
const storageKey = "samurai.board-courses.v1";
const names = Object.keys(tracks);
const idPattern = /^(embedded|rtl)\/([1-9]|1[0-6])$/;
const format = n => String(n).padStart(2, "0");
const practical = "https://github.com/statura-v/put-samuraya/tree/main/projects/first-board";
const repo = location.protocol === "file:" ? "../projects/first-board/README.md" : practical;
if (location.protocol === "file:") byId("home").href = "../../coding_teach/index.html";
if (location.hostname === "127.0.0.1" && location.port === "8765" && location.pathname.startsWith("/hardware/")) byId("home").href = "/";
const html = str => str.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
let records = {};
const notice = text => { byId("notice").textContent = text; };

function validate(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw Error();
  const clean = {};
  for (const [id, entry] of Object.entries(value)) {
    if (!idPattern.test(id) || !entry || typeof entry !== "object" ||
        typeof entry.note !== "string" || entry.note.length > 2000 ||
        typeof entry.done !== "boolean" || typeof entry.correct !== "boolean") throw Error();
    clean[id] = {note:entry.note, done:entry.done, correct:entry.correct};
  }
  return clean;
}
function save() {
  try { localStorage.setItem(storageKey, JSON.stringify(records)); }
  catch { notice("Память браузера недоступна. Скачайте журнал перед закрытием."); }
}
try { records = validate(JSON.parse(localStorage.getItem(storageKey) || "{}")); }
catch { notice("Не удалось прочитать журнал. До закрытия страницы скачайте новую копию."); }

byId("export").onclick = () => {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([JSON.stringify({version:1, records}, null, 2)], {type:"application/json"}));
  link.download = "board-progress.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 5000);
};
byId("import").onclick = () => byId("file").click();
byId("file").onchange = async event => {
  const [file] = event.target.files;
  event.target.value = "";
  if (!file) return;
  try {
    if (file.size > 500000) throw Error();
    const data = JSON.parse(await file.text());
    if (data.version !== 1) throw Error();
    const next = validate(data.records);
    if (!confirm("Заменить журнал обеих веток данными из файла?")) return;
    records = next;
    notice("Журнал загружен.");
    save();
    display();
  } catch { notice("Не удалось прочитать журнал. Выберите JSON, скачанный с этой страницы."); }
};

// A bit model and an AXI4-Stream trace. Buttons keep keyboard focus on updates.
function trial(kind) {
  const isC = kind === "embedded";
  byId("trial").textContent = isC ? "Соберите байт" : "Задержите слово";
  byId("prompt").textContent = isC
    ? "Нажимайте на нули и единицы. Сложите веса под единицами. Получите 73, затем измените только бит 3. На сколько изменилось число?"
    : "Слово принято на такте, когда VALID и READY равны 1. TLAST отмечает последнее слово C. Переключайте READY, чтобы задержать C на два такта. Когда завершится пакет?";
  const model = byId("model");
  const row = (name, body) => '<div class="row"><span>' + name + '</span>' + body + '</div>';
  const each = fn => Array.from({length:8},(_,i) => fn(i)).join("");
  model.innerHTML = row(isC ? "Бит" : "Такт", each(i => "<span>"+(isC ? 7-i : i+1)+"</span>"))
    + row(isC ? "Значение" : "READY", each(i => '<button data-id="'+i+'" aria-label="'+
      (isC ? 'Бит '+(7-i) : 'READY на такте '+(i+1))+'"></button>'))
    + '<div id="signals"></div><output id="result" aria-live="polite"></output>';
  let state;
  function paint() {
    const cells = fn => each(i => "<b>"+fn(i)+"</b>");
    model.querySelectorAll("button").forEach((btn, i) => {
      btn.textContent = state[i];
      btn.setAttribute("aria-pressed", String(Boolean(state[i])));
    });
    let text;
    if (isC) {
      const value = Number.parseInt(state.join(""), 2);
      byId("signals").innerHTML = row("Вес", cells(i => 1 << (7-i)));
      text = value + " в десятичной · 0x" + value.toString(16).padStart(2,"0").toUpperCase() + " в шестнадцатеричной";
    } else {
      let count = 0, last = 0;
      const data = [], taken = [];
      state.forEach((ready, i) => {
        data.push("ABC"[count] || "·");
        taken.push(ready && count < 3 ? 1 : 0);
        if (taken[i]) { count++; last = i+1; }
      });
      byId("signals").innerHTML = row("VALID", cells(i => +(data[i] !== "·"))) +
        row("Слово", cells(i => data[i])) + row("TLAST", cells(i => +(data[i] === "C"))) +
        row("Принято", cells(i => taken[i] ? "✓" : "·"));
      text = "Передано " + count + " из 3" + (count === 3 ? " · C принято на такте " + last : " · пакет ещё идёт");
    }
    byId("result").textContent = text;
  }
  model.querySelectorAll("button").forEach((btn, i) => btn.onclick = () => { state[i] ^= 1; paint(); });
  byId("restart").onclick = () => {
    state = isC ? [0,1,0,0,0,0,0,1] : [1,1,1,1,1,1,1,1];
    paint();
  };
  byId("restart").onclick();
}

function display() {
  const hash = location.hash.slice(1);
  const [kind, no] = (idPattern.test(hash) || names.includes(hash) ? hash : "embedded").split("/");
  const track = tracks[kind];
  const items = track.lessons;
  const first = items.findIndex((_, i) => !records[kind+"/"+(i+1)]?.done);
  const n = Number(no) || (first < 0 ? items.length : first+1);
  const id = kind + "/" + n;
  const item = records[id] ??= {done:false, correct:false, note:""};
  const [title, theory, example, assignment, criterion, question, answer, hint, why, chapter, lab] = items[n-1];
  const previous = byId("model").dataset.kind;
  if (kind !== previous) {
    trial(kind);
    byId("model").dataset.kind = kind;
  }
  document.title = title + " · " + track.title;
  names.forEach(name => byId("tab-"+name).setAttribute("aria-current", name === kind ? "page" : "false"));
  const path = byId("path");
  function progress() {
    let count = 0;
    path.innerHTML = items.map(([name],i) => {
      const done = records[kind+"/"+(i+1)]?.done;
      count += Number(Boolean(done));
      return (i%4 === 0 ? "<h3>" + track.phases[i/4] + "</h3>" : "")
        + '<a href="#'+kind+'/'+(i+1)+'" aria-current="'+(i+1 === n ? 'step' : 'false')+'"><b>'
        + (done ? '<span aria-label="Готово">✓</span>' : format(i+1))+"</b><span>"+name+"</span></a>";
    }).join("");
    byId("counter").textContent = count + " из " + items.length;
    byId("progress").value = count;
  }
  progress();
  byId("outline").open = !matchMedia("(max-width: 760px)").matches;
  const lesson = byId("lesson");
  const reference = lab === "local" ? repo : "labs.html#" + lab;
  const hintLink = lab === "local" ? "Исходники и тесты" : "Практикум";
  const nav = (num,label) => '<a href="#'+kind+'/'+num+'">'+label+'</a>';
  const end = n === items.length;
  lesson.innerHTML = `
    <div class="label">Неделя ${format(n)} · ${track.phases[Math.floor((n-1)/4)]}</div>
    <h2>${title}</h2>
    ${n === 1 ? '<p class="lead">'+track.goal+' <a href="'+repo+'">Установка инструментов и файлы для занятий ↗</a></p>' : ''}
    <p>${theory}</p>
    ${example.split(/\n\n(?=\/\/)/).map(block => '<pre tabindex="0"><code>'+html(block)+'</code></pre>').join("")}
    <h3>Самостоятельная работа</h3>
    <p>${assignment}</p>
    <p class="check"><strong>Как проверить</strong> · ${criterion}</p>
    <nav class="links" aria-label="По теме">
      <a href="book.html#${chapter}">Глава ${chapter}</a>
      <a href="book.html#${chapter}/lab">Опыт</a>
      <a href="book.html#${chapter}/quiz">Тест главы</a>
      ${lab ? '<a href="'+reference+'">'+hintLink+' ↗</a>' : ''}
    </nav>
    <form id="quiz">
      <h3>Проверьте себя</h3>
      <label for="number">${question}</label>
      <div class="answer">
        <input id="number" placeholder="Целое число" autocomplete="off" maxlength="12" required>
        <button type="submit">Проверить</button>
      </div>
      <div id="feedback" role="status">${item.correct ? 'Ранее отвечено верно. ' + why : ''}</div>
      <details><summary>Подсказка</summary><p>${hint}</p></details>
    </form>
    <label for="note">Журнал недели</label>
    <textarea id="note" rows="3" maxlength="2000" placeholder="Что получилось, где была ошибка и как её нашли?"></textarea>
    <label class="done"><input type="checkbox" id="finished"> Практика выполнена, могу объяснить решение</label>
    <nav class="paging" aria-label="Переход между неделями">
      ${n > 1 ? nav(n-1,"← Назад") : ""}
      ${end ? '<a href="'+byId("home").getAttribute("href")+'">В академию ↗</a>' : nav(n+1,"Неделя "+(n+1)+" →")}
    </nav>
  `;
  byId("quiz").onsubmit = event => {
    event.preventDefault();
    const value = byId("number").value.trim().replace("−","-");
    const result = byId("feedback");
    if (!/^[+-]?\d+$/.test(value)) result.textContent = "Введите целое число в десятичной записи.";
    else if (Number(value) !== answer) result.textContent = "Пока не совпало. " + hint;
    else {
      item.correct = true;
      save();
      result.textContent = "Верно. " + why;
    }
  };
  byId("note").value = item.note;
  byId("note").oninput = event => { item.note = event.target.value; save(); };
  byId("finished").checked = item.done;
  byId("finished").onchange = event => {
    item.done = event.target.checked;
    save();
    progress();
  };
  if (no) {
    lesson.focus({preventScroll:true});
    lesson.scrollIntoView({block:"start"});
  } else window.scrollTo(0,0);
}

window.addEventListener("hashchange", display);
document.addEventListener("click", event => {
  // The current hash does not fire hashchange. This also closes the mobile list.
  const link = event.target.closest("a");
  if (link && link.getAttribute("href") === location.hash) {
    event.preventDefault();
    display();
  }
});
display();
