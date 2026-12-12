// Render the examples shown in the text, using exactly the browser's plots.
const fs = require("node:fs");
const path = require("node:path");
const lab = require("../docs/radio.js");

const cases = {
  f13: lab.qpsk(0),
  f14: lab.pilot(90, true),
  f15: lab.qam(1, 3),
  f16: lab.qam(-0.4, 1.8, true),
  f17: lab.ofdm(0, 1),
  f18: lab.prefix(2, 2)
};
for (const [id, model] of Object.entries(cases)) {
  const name = path.join(__dirname, "../docs/figures", id + ".svg");
  const source = model.items.replaceAll("><", ">\n<") + "\n";
  if (process.argv.includes("--check")) {
    if (fs.readFileSync(name, "utf8").replaceAll("\r\n","\n") !== source)
      throw new Error("Run node tools/radio_figures.js to update " + id);
  } else {
    fs.writeFileSync(name, source);
  }
}
console.log("PASS: " + Object.keys(cases).length + " radio figures");
