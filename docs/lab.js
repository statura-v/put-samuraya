"use strict";

// Small, independent demonstrations use the same numbers as the printed examples.
function insertLab(id, article) {
  function panel(after, title, prompt, controls = "") {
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

  // These two examples keep state between clock edges.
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
}
