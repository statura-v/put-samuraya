"use strict";

function addKnowledgeCheck(id, container) {
  const items = questions[id];
  const panel = document.createElement("section");
  panel.className = "knowledge";
  panel.setAttribute("aria-label", "Проверка знаний");
  container.append(panel);
  const el = (parent, tag, text = "", cls = "") => {
    const child = document.createElement(tag);
    if (cls) child.className = cls;
    child.textContent = text;
    parent.append(child);
    return child;
  };
  const top = el(panel,"div","","quiz-label");
  el(top,"span","САМОПРОВЕРКА");
  const counter = el(top,"span");
  el(panel,"h2","Проверьте себя");
  const summary = el(panel,"p","","quiz-summary");
  const form = el(panel,"form");
  const feedback = el(panel,"div","","quiz-feedback");
  feedback.setAttribute("role","status");
  feedback.tabIndex = -1;
  let previous = [];
  const history = row => {
    summary.textContent = row.attempts
      ? "Последний результат " + row.last + "/3 · Лучший " + row.best + "/3 · Попыток " + row.attempts +
        (row.temporary ? " · Только до закрытия страницы" : "")
      : "Выберите по одному ответу. Объяснения появятся после проверки.";
  };
  function attempt() {
    form.replaceChildren();
    feedback.replaceChildren();
    history(scores.get(id));
    const selected = new Array(items.length);
    let graded = false;
    const groups = items.map((item, i) => {
      const field = el(form,"fieldset");
      el(field, "legend", (i + 1) + ". " + item.prompt);
      const order = [0,1,2];
      for (let j = 2; j > 0; j--) {
        const index = Math.floor(Math.random()*(j+1));
        [order[j],order[index]] = [order[index],order[j]];
      }
      if (previous[i] === order.join()) order.push(order.shift());
      previous[i] = order.join();
      for (const index of order) {
        const label = el(field, "label");
        const radio = el(label, "input");
        radio.type = "radio";
        radio.name = id + "-" + i;
        radio.value = String(index);
        radio.onchange = () => { if (!graded) {selected[i] = index; update();} };
        el(label,"span",item.choices[index]);
      }
      return field;
    });
    const check = el(form,"button","Проверить ответы","grade");
    check.type = "submit";
    function update() {
      const answered = selected.filter(Number.isInteger).length;
      counter.textContent = "Выбрано " + answered + " из " + items.length;
      check.disabled = answered !== items.length;
    }
    update();
    form.onsubmit = event => {
      event.preventDefault();
      if (graded || check.disabled) return;
      graded = true;
      let right = 0;
      groups.forEach((field, i) => {
        const item = items[i];
        const correct = selected[i] === item.correct;
        if (correct) right++;
        for (const input of field.querySelectorAll("input")) {
          input.disabled = true;
          if (Number(input.value) === item.correct) input.parentElement.classList.add("correct");
          else if (input.checked) input.parentElement.classList.add("incorrect");
        }
        const why = el(field, "p", "", "reason");
        el(why, "strong", correct ? "Верно. " : "Правильный ответ — " + item.choices[item.correct] + ". ");
        why.append(item.why);
      });
      const row = scores.record(id,right);
      history(row);
      check.hidden = true;
      counter.textContent = "Результат " + right + " из 3";
      const mistakes = items.map((item,i)=>item.correct === selected[i] ? null : i+1).filter(Boolean);
      const advice = right === 3 ? "Всё верно" :
        (mistakes.length === 1 ? "Разберите вопрос " : "Разберите вопросы ") + mistakes.join(", ");
      el(feedback,"strong",right + " из 3 · " + advice);
      el(feedback,"p", right===3 ? "Попробуйте объяснить результат опыта своими словами, затем переходите дальше."
        : "Под каждым вопросом есть объяснение. Проверьте рассуждение на опыте и попробуйте ещё раз.");
      const actions = el(feedback,"div","","quiz-actions");
      const retry = el(actions,"button","Пройти ещё раз","grade");
      retry.type = "button";
      retry.onclick = () => {
        attempt();
        panel.scrollIntoView({block:"start"});
        form.querySelector("input").focus({preventScroll:true});
      };
      const review = el(actions,"button","Разобрать ответы","review");
      review.type = "button";
      review.onclick = () => groups[(mistakes[0] || 1)-1].scrollIntoView({block:"start"});
      feedback.focus({preventScroll:true});
      feedback.scrollIntoView({block:"nearest"});
      window.dispatchEvent(new CustomEvent("practice-score", {detail:id}));
    };
  }
  attempt();
  return panel;
}
