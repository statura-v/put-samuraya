"use strict";

function renderModel(id, panel) {
  const [title, prompt, inputs, compute] = workshops[id];
  const anchor = id === "S02" ? "ddr" : id.toLowerCase();
  const box = panel(anchor, title, prompt);
  const controls = box.querySelector(".lab-controls");
  const graphic = document.createElement("div");
  const note = document.createElement("p");
  graphic.className = "visual";
  note.className = "model-note";
  box.classList.add("experiment");
  box.querySelector(".lab-readout").before(graphic);
  box.append(note);

  function node(parent, tag, text = "", cls = "") {
    const child = document.createElement(tag);
    if (cls) child.className = cls;
    child.textContent = text;
    parent.append(child);
    return child;
  }

  const fields = inputs.map(item => {
    const label = node(controls, "label", item.name);
    const field = node(label, item.options ? "select" : "input");
    field.setAttribute("aria-label", item.name);
    if (item.options) {
      item.options.forEach((value,i) => field.add(new Option(value,i)));
      field.value = item.value;
    } else if (item.flag) {
      field.type = "checkbox";
      field.checked = item.value;
      label.prepend(field);
    } else {
      label.className = "slider";
      Object.assign(field, {type:"range", min:item.min, max:item.max, step:item.step, value:item.value});
      node(label,"span","","current-value");
    }
    field.oninput = update;
    return field;
  });

  function plot(type, values) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 480 185");
    svg.setAttribute("role","img");
    graphic.append(svg);
    const drawing = (tag, attrs, value) => {
      const shape = document.createElementNS(svg.namespaceURI,tag);
      for (const [k,v] of Object.entries(attrs)) shape.setAttribute(k,v);
      if (value !== undefined) shape.textContent = value;
      svg.append(shape);
    };
    const line = (x1,y1,x2,y2,color="#90a5a9",width=1.5) => drawing("line",{x1,y1,x2,y2,stroke:color,"stroke-width":width});
    const label = (x,y,text) => drawing("text",{x,y,fill:"#1d3b44","font-size":15,"text-anchor":"middle"},text);
    if (type === "iq") {
      const [i,q] = values;
      svg.setAttribute("aria-label","Точка I = "+i+", Q = "+q);
      drawing("circle",{cx:240,cy:94,r:67,stroke:"#a0bdba",fill:"none","stroke-dasharray":"5 5"});
      line(108,94,372,94); line(240,9,240,179);
      label(386,99,"I"); label(260,17,"Q");
      label(173,120,"−1"); label(307,120,"+1");
      drawing("circle",{cx:240-67*i,cy:94+67*q,r:8,fill:"white",stroke:"#7c9496","stroke-width":2});
      line(240,94,240+67*i,94-67*q,"#096f65",4);
      drawing("circle",{cx:240+67*i,cy:94-67*q,r:10,fill:"#ffda62",stroke:"#152f3b","stroke-width":3});
    } else {
      const [rate,alias] = values;
      const x = f => 240+400*f/rate;
      svg.setAttribute("aria-label","Тоны 1 кГц и "+alias+" кГц");
      line(40,143,440,143); line(240,20,240,149);
      for (const f of [-rate/2,0,rate/2]) label(x(f),167,f+" кГц");
      if (alias === 1) {
        line(x(1),142,x(1),38,"#086956",7);
        label(x(1),27,"Оба · 1 кГц");
      } else {
        line(x(1),142,x(1),32,"#086956",6);
        line(x(alias),142,x(alias),74,"#a34a24",5);
        label(x(1),23,"1 кГц"); label(x(alias),62,alias+" кГц");
      }
    }
  }

  function update() {
    const values = fields.map((field,i) => {
      if (field.type === "checkbox") return field.checked;
      if (field.type === "range") {
        field.nextElementSibling.textContent = Number(field.value).toLocaleString("ru-RU") + " " + inputs[i].unit;
      }
      return Number(field.value);
    });
    const model = compute(...values);
    graphic.replaceChildren();
    graphic.className = "visual view-" + model.view;
    box.querySelector(".lab-readout output").textContent = model.value;
    note.textContent = model.note;

    if (model.view === "radio") {
      graphic.innerHTML = model.items;
      const svg = graphic.querySelector("svg");
      if (["F13","F14","F15","F16"].includes(id)) {
        // On narrow screens the plot and its numeric legend stack vertically.
        const plot = svg.cloneNode(true);
        plot.setAttribute("class","compact-plot");
        plot.setAttribute("viewBox","0 58 440 " + (Number(svg.getAttribute("height"))-58));
        plot.removeAttribute("width");
        plot.removeAttribute("height");
        const values = [...plot.querySelectorAll('text[x="471"]')];
        const legend = node(graphic,"div","","compact-legend");
        for (let i=0; i<values.length; i+=2) {
          const item = node(legend,"div");
          node(item,"span",values[i].textContent);
          if (values[i+1]) node(item,"b",values[i+1].textContent);
        }
        graphic.insertBefore(plot,legend);
      }
      return;
    }
    if (["iq","spectrum"].includes(model.view)) return plot(model.view, model.items);
    if (model.view === "cache") {
      const line = node(graphic, "div", "", "cache-lines");
      node(line, "span").style.marginLeft = 100 * model.items[0] / 128 + "%";
      return;
    }
    if (model.view === "trace") {
      const ruler = node(graphic, "div", "", "model-row ruler");
      node(ruler, "b", id === "F06" ? "Интервал" : "Фронт");
      const cells = node(ruler, "span", "", "cells");
      for (let i = 1; i <= model.items[0][1].length; i++) node(cells, "span", i);
    }
    for (const [label, value, max, offset = 0] of model.items) {
      const row = node(graphic, "div", "", "model-row");
      if (model.view === "flow") {
        row.classList.toggle("reached", value);
        node(row, "span", label);
      } else if (model.view === "trace") {
        node(row, "b", label);
        const chart = node(row, "span", "", "cells");
        chart.setAttribute("aria-label",label+" по тактам "+value.join(" "));
        for (const bit of value) node(chart, "span", bit, bit ? "high" : "");
      } else if (model.view === "bars") {
        node(row, "span", label);
        const bar = node(row, "span", "", "bar-track");
        const fill = node(bar, "span");
        fill.style.width = 100*value/max + "%";
        fill.style.marginLeft = 100*offset/max + "%";
        node(row, "b", Number(value.toFixed(3)).toLocaleString("ru-RU"));
      } else {
        node(row, "span", label);
        node(row, "b", value);
      }
    }
  }
  const reset = node(controls,"button","Сброс","reset");
  reset.type = "button";
  reset.onclick = () => {
    fields.forEach((field,i) => {
      if (inputs[i].flag) field.checked = inputs[i].value;
      else field.value = inputs[i].value;
    });
    update();
  };
  update();
}
