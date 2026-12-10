"use strict";

// Small, independent demonstrations use the same numbers as the printed examples.
function insertLab(id, article) {
  function panel(after, title, prompt, controls) {
    const node = document.createElement("section");
    node.className = "lab";
    node.innerHTML = '<h3><small>ОПЫТ В БРАУЗЕРЕ</small></h3><p></p><div class="lab-controls"></div>' +
      '<div class="lab-readout" role="status"><output></output></div>';
    node.querySelector("h3").append(title);
    node.querySelector("p").textContent = prompt;
    node.querySelector(".lab-controls").innerHTML = controls;
    const image = article.querySelector('img[src$="/' + after + '.svg"]');
    const figure = image.closest("figure, p") || image;
    const anchor = figure.nextElementSibling;
    if (id === "S01") {
      const section = [...article.querySelectorAll("h2")].find(h => h.textContent.includes("фронт такта"));
      (section?.nextElementSibling?.nextElementSibling || figure).after(node);
    }
    else if (anchor && anchor.matches("p")) anchor.after(node);
    else figure.after(node);
    return node;
  }

  if (workshops[id]) return renderModel(id, panel);

  if (id === "S01" || id === "F01") {
    const two = id === "F01";
    const p = panel(two ? "f01" : "s01", two ? "Как бит проходит через два регистра" : "Зажгите светодиод одним фронтом",
      two ? "Подайте единицу на один фронт, затем верните вход в ноль. Следите за вторым регистром." :
        "Включите D и WE, подайте фронт. Затем снимите WE, смените D и повторите. Что удерживает светодиод?",
      '<label><input type="checkbox" name="d">Вход D</label>' +
      (two ? "" : '<label><input type="checkbox" name="we">Запись WE</label>') +
      '<button class="clock">Подать фронт ↑</button><button class="reset">Сброс</button>');
    const input = p.querySelector('[name="d"]');
    const enable = p.querySelector('[name="we"]');
    const lamp = document.createElement("span");
    lamp.className = "lamp";
    p.querySelector(".lab-readout").append(lamp);
    let a = 0, b = 0, cycle = 0;
    function draw() {
      const q = two ? b : a;
      lamp.classList.toggle("on", Boolean(q));
      p.querySelector("output").textContent = "Такт " + cycle + "  ·  " +
        (two ? "A = " + a + " · B = " + b : "Q = " + a) + (q ? " · светится" : " · погашен");
    }
    p.querySelector(".clock").onclick = () => {
      cycle++;
      b = a;
      if (!enable || enable.checked) a = Number(input.checked);
      draw();
    };
    p.querySelector(".reset").onclick = () => {
      cycle = a = b = 0;
      input.checked = false;
      if (enable) enable.checked = false;
      draw();
    };
    draw();
  }

  if (id === "S02") {
    const p = panel("ddr", "Передать 4096 байтов", "Сохраняйте общий объём. Измените размер запроса и сравните, сколько времени уходит только на подготовку.",
      '<label>Байтов за запрос <select><option>64</option><option>128</option><option>256</option>' +
      '<option>512</option><option>1024</option><option>2048</option><option>4096</option></select></label>');
    const size = p.querySelector("select");
    size.onchange = () => {
      const count = 4096 / Number(size.value);
      p.querySelector("output").textContent = "Запросов — " + count + ". Подготовка — " +
        (count * 80) + " нс. Данные — 1024 нс. Всего — " + (count * 80 + 1024) + " нс.";
    };
    size.onchange();
  }

  if (id === "S14") {
    const p = panel("s14", "Один буфер на границе строк", "Сдвигайте начало 64-байтового буфера внутри первой строки. В какой позиции вторая строка больше не нужна?",
      '<label>Сдвиг <input type="range" min="0" max="63" value="16"></label>');
    const slider = p.querySelector("input");
    const track = document.createElement("div");
    track.className = "cache-lines";
    track.innerHTML = "<span></span>";
    p.append(track);
    slider.oninput = () => {
      const offset = Number(slider.value);
      p.querySelector("output").textContent = "Сдвиг " + offset + " Б · Первая строка " + (64 - offset) +
        " Б · Вторая строка " + offset + " Б";
      track.firstChild.style.marginLeft = (offset / 128 * 100) + "%";
    };
    slider.oninput();
  }

  if (id === "S38") {
    const p = panel("s38", "Остановите потребителя", "В кольце уже 128 КиБ. Источник подаёт ещё 192 КиБ каждую миллисекунду. Найдите границу переполнения.",
      '<label>Пауза <input type="range" min="0" max="6" step="0.25" value="2"></label>');
    const input = p.querySelector("input");
    const scale = document.createElement("div");
    scale.className = "scale";
    scale.innerHTML = "<span></span>";
    p.append(scale);
    input.oninput = () => {
      const ms = Number(input.value);
      const total = 128 + ms * 192;
      p.querySelector("output").textContent = ms.toLocaleString("ru-RU") + " мс · " +
        (total <= 1024 ? "Свободно " + (1024 - total) + " КиБ" : "Не поместится " + (total - 1024) + " КиБ");
      scale.firstChild.style.width = Math.min(100, total / 1024 * 100) + "%";
      scale.firstChild.style.background = total > 1024 ? "#b84328" : "";
    };
    input.oninput();
  }

  if (id === "F04") {
    const p = panel("f04", "Найдите границу решения", "Семь отсчётов по +2 остаются на месте. Измените только последний отсчёт и найдите точное равенство.",
      '<label>Последний отсчёт <input type="range" min="-24" max="4" value="-18"></label>');
    const input = p.querySelector("input");
    input.oninput = () => {
      const value = Number(input.value);
      const total = 14 + value;
      p.querySelector("output").textContent = "14 + (" + value + ") = " + total +
        (total === 0 ? " · ровно на границе" : total > 0 ? " · выше нуля" : " · ниже нуля");
    };
    input.oninput();
  }
}
