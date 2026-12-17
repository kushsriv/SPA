// FedCAST class presentation (RV College format), built with pptxgenjs.
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/root/.claude/skills/synced/4a9dc552-53e3-4b8c-9899-94d1f6fd87a8_45dfa562-bf83-40fb-974f-7ea1e89ec684/pptx/scripts/apply_theme.js");

const THEME = {
  name: "FedCAST",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1A1A1A", lt1: "FFFFFF", dk2: "1D3F66", lt2: "F1F3F6",
    accent1: "1D5C8C", accent2: "B5651D", accent3: "2E7D5B", accent4: "A23B3B",
    accent5: "8A8F98", accent6: "6B4C9A", hlink: "1D5C8C", folHlink: "6B4C9A",
  },
};
const HEX = { blue: "1D5C8C", amber: "B5651D", green: "2E7D5B", red: "A23B3B", gray: "8A8F98", violet: "6B4C9A", grid: "E3E6EA", muted: "5C6470" };
const TINT = { blue: "EAF1F8", amber: "FBF0E2", green: "E7F3EC", red: "F8EAEA", gray: "F1F2F4" };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "Communicating by Value: FedCAST";
pres.subject = "Stream Processing Analytics project presentation";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "TITLE",
  background: { color: "FFFFFF" },
  objects: [
    { text: { text: "RV College of Engineering", options: { x: 0.45, y: 0.3, w: 3.2, h: 0.4, fontSize: 13, bold: true, color: C.text2, isTextBox: true, margin: 0 } } },
    { text: { text: "Go, change the world", options: { x: 3.5, y: 4.85, w: 3, h: 0.35, fontSize: 16, italic: true, color: C.text1, align: "center", fontFace: "Cambria", isTextBox: true } } },
  ],
  placeholders: [],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  margin: [0.4, 0.45, 0.4, 0.45],
  objects: [
    { text: { text: "RV College of Engineering", options: { x: 0.45, y: 0.22, w: 2.4, h: 0.3, fontSize: 10, bold: true, color: C.text2, isTextBox: true, margin: 0 } } },
    { text: { text: "Go, change the world", options: { x: 7.3, y: 0.2, w: 2.3, h: 0.32, fontSize: 12, italic: true, bold: true, color: C.text1, align: "right", fontFace: "Cambria", isTextBox: true, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: 2.5, y: 0.14, w: 5, h: 0.5, fontSize: 22, color: C.text1, align: "center", fontFace: "Cambria", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "headline", type: "body", x: 0.45, y: 0.82, w: 9.1, h: 0.42, fontSize: 15, bold: true, color: C.text1, margin: 0, valign: "middle" }, text: "" } },
  ],
  slideNumber: { x: 9.2, y: 5.25, w: 0.4, h: 0.25, fontSize: 10, color: HEX.muted, align: "right" },
});

// ------------------------------------------------------------------ helpers
let n = 0;
function content(section, title, headline) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  s.addText(headline, { placeholder: "headline" });
  return s;
}
const HEAD = { blue: "accent1", amber: "accent2", green: "accent3", red: "accent4", gray: "tx1" };
function card(s, x, y, w, h, tint, head, headColor, body, opt = {}) {
  if (Array.isArray(headColor) || (typeof headColor === "string" && headColor.length > 12)) {
    opt = body || {}; body = headColor; headColor = HEAD[tint];   // heading colour follows the card tint
  }
  n += 1;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: TINT[tint] }, line: { color: TINT[tint] }, rectRadius: 0.08, objectName: `card-${n}` });
  const runs = [{ text: head, options: { bold: true, color: headColor, fontSize: opt.headSize || 15, breakLine: true } }];
  const lines = Array.isArray(body) ? body : [body];
  lines.forEach((t, i) => {
    if (typeof t === "string") runs.push({ text: t, options: { fontSize: opt.bodySize || 13, color: C.text1, breakLine: i < lines.length - 1, paraSpaceBefore: 3 } });
    else runs.push({ text: t.text, options: { fontSize: opt.bodySize || 13, color: C.text1, bold: !!t.bold, breakLine: !!t.br, paraSpaceBefore: 3 } });
  });
  s.addText(runs, { x: x + 0.12, y: y + 0.08, w: w - 0.24, h: h - 0.16, valign: "top", isTextBox: true, margin: 2, objectName: `card-text-${n}` });
}
function stat(s, x, y, w, h, tint, num, numColor, label, numSize = 30) {
  n += 1;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: TINT[tint] }, line: { color: TINT[tint] }, rectRadius: 0.08, objectName: `stat-${n}` });
  s.addText([
    { text: num, options: { fontFace: "Cambria", bold: true, fontSize: numSize, color: numColor, breakLine: true } },
    { text: label, options: { fontSize: 12, color: C.text1 } },
  ], { x: x + 0.1, y: y + 0.05, w: w - 0.2, h: h - 0.1, align: "center", valign: "middle", isTextBox: true, margin: 0, objectName: `stat-text-${n}` });
}
function note(s, x, y, w, text, h = 0.4) {
  s.addText(text, { x, y, w, h, fontSize: 12.5, color: C.text1, isTextBox: true, margin: 0, valign: "top" });
}
const CHART = {
  catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  titleFontFace: "+mn-lt", valAxisTitleFontFace: "+mn-lt", catAxisTitleFontFace: "+mn-lt",
  dataLabelFontSize: 10, dataLabelColor: "333333", legendFontSize: 11, legendColor: "333333",
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" },
  valAxisLineShow: false, catAxisLineShow: true,
};

// ================================================================== slides
// 1 title
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Opening" });
s.addText("Communicating by Value", { x: 0.8, y: 1.45, w: 8.4, h: 0.7, fontFace: "Cambria", fontSize: 34, color: C.accent1, align: "center", isTextBox: true });
s.addText("Budget-aware federated stream clustering over Apache Kafka for evolving, non-IID edge streams",
  { x: 1.2, y: 2.15, w: 7.6, h: 0.6, fontSize: 15, italic: true, color: C.accent6, align: "center", isTextBox: true });
s.addText([
  { text: "Team members: add your names", options: { fontSize: 15, color: C.accent1, breakLine: true } },
  { text: "Department of Computer Science and Engineering", options: { fontSize: 13, color: C.accent1, breakLine: true } },
  { text: "Stream Processing Analytics", options: { fontSize: 13, color: C.accent1 } },
], { x: 1.5, y: 3.0, w: 7, h: 1.0, align: "center", isTextBox: true });
s.addNotes("Introduce the team. One line: our project decides what many devices should send so one shared model stays accurate while using as few bytes as possible. The title means: send what is valuable, not what changed most.");

// 2 study at a glance
s = content("Opening", "The Study at a Glance", "Devices should send the update that helps the shared model most, not the one that changed most");
card(s, 0.45, 1.4, 2.95, 1.55, "blue", "The question", "Many devices share one model over a slow, paid network. Which update should each device send?", { headSize: 14 });
card(s, 3.53, 1.4, 2.95, 1.55, "amber", "What we did", ["We worked out the exact value of every update and built ", { text: "FedCAST", bold: true }, ", which sends the most valuable ones over Apache Kafka."], { headSize: 14 });
card(s, 6.61, 1.4, 2.95, 1.55, "green", "What we tested", "8 datasets, including real sensor, gas and forest data, over 6,000 runs, a real Kafka broker and 10 containers.", { headSize: 14 });
stat(s, 0.45, 3.1, 2.95, 1.45, "red", "82.5%", C.accent4, "of fair head-to-head tests won against the usual method when the data changes");
stat(s, 3.53, 3.1, 2.95, 1.45, "blue", "99%", C.accent1, "of the best possible choice when picking which updates to send");
stat(s, 6.61, 3.1, 2.95, 1.45, "green", "0 of 758", C.accent3, "updates lost while Kafka was switched off for 22 seconds");
note(s, 0.45, 4.7, 9.1, [{ text: "FedCAST does not win everywhere. ", options: { bold: true } }, { text: "When the data does not change, the usual method is just as good. We show both." }]);
s.addNotes("Read the three boxes left to right: the question, what we built, how we tested it. The three big numbers are our main results, explained on later slides. Say clearly that on unchanging data it is only a tie.");

// 3 background example
pres.addSection({ title: "Background" });
s = content("Background", "Background", "Ten sensors, one shared picture, and a small data budget");
const flow = [["Sensors measure", "Each of 10 sensors records temperatures in its own room", "blue", C.accent1],
  ["Keep a summary", "Each keeps a small summary: groups of similar readings", "amber", C.accent2],
  ["Send some updates", "Over Kafka, within a budget of a few bytes per second", "green", C.accent3],
  ["Shared picture", "\"Most rooms 22°C, server room 30°C, kitchen 26°C\"", "red", C.accent4]];
flow.forEach(([h, b, t, col], i) => {
  const x = 0.45 + i * 2.33;
  card(s, x, 1.45, 2.05, 1.5, t, h, col, b, { headSize: 14, bodySize: 12.5 });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.07, y: 2.07, w: 0.24, h: 0.26, fill: { color: HEX.muted }, line: { color: HEX.muted }, objectName: `arrow-${i}` });
});
s.addText([{ text: "Clustering ", options: { bold: true } }, { text: "means finding these groups. The groups are called clusters. The central computer that combines all summaries is the " }, { text: "coordinator", options: { bold: true } }, { text: "." }],
  { x: 0.45, y: 3.2, w: 9.1, h: 0.5, fontSize: 14, color: C.text1, isTextBox: true, margin: 0 });
s.addText([{ text: "The catch: ", options: { bold: true } }, { text: "every byte costs money or battery, so a sensor can only send a little. It must choose what to send." }],
  { x: 0.45, y: 3.8, w: 9.1, h: 0.5, fontSize: 14, color: C.text1, isTextBox: true, margin: 0 });
s.addNotes("Use the building example. Sensors cannot send every reading because the network is slow or costs money. Each sensor keeps a summary and sends updates to the coordinator, which builds one shared picture and sends it back.");

// 4 three problems
s = content("Background", "Why It Is Hard", "Three things make this hard at the same time");
card(s, 0.45, 1.45, 2.95, 1.65, "blue", "1. Every device is different", "The server-room sensor never sees 22°C. Each device sees only its own slice of the world (\"non-IID\" data).", { headSize: 15, bodySize: 13 });
card(s, 3.53, 1.45, 2.95, 1.65, "amber", "2. The data changes", "If the air conditioning breaks, a new hot group appears at 35°C. Old patterns fade (\"concept drift\").", { headSize: 15, bodySize: 13 });
card(s, 6.61, 1.45, 2.95, 1.65, "green", "3. Bytes are limited", "Each device has a hard byte budget over slow or paid links (mobile, rural, battery).", { headSize: 15, bodySize: 13 });
note(s, 0.45, 3.4, 9.1, [{ text: "Existing methods: ", options: { bold: true } }, { text: "send on a timer (wasteful when nothing changes, slow when everything does), or send the biggest change (\"top-k\", the federated-learning standard)." }], 0.7);
s.addNotes("Three problems: devices see different data, the data changes over time, and every byte is limited. Then say what others do: a timer, or send the biggest change. We show the biggest change is often the wrong choice.");

// 5 key idea
s = content("Background", "The Key Idea", "The biggest change is not always the most useful one");
card(s, 0.45, 1.4, 4.45, 1.45, "gray", "Update A: 200 new readings at 22°C", ["A big change, but the coordinator already knows \"rooms are about 22°C\". ", { text: "It learns nothing new.", bold: true }], { headSize: 14 });
card(s, 5.1, 1.4, 4.45, 1.45, "red", "Update B: 6 new readings at 35°C", ["A tiny change, but it is a brand-new hot spot. ", { text: "Very important.", bold: true }], { headSize: 14, });
s.addChart(pres.charts.BAR, [
  { name: "Size of change", labels: ["Update A", "Update B"], values: [100, 3] },
  { name: "Real value to the coordinator", labels: ["Update A", "Update B"], values: [0, 100] },
], { x: 0.45, y: 2.95, w: 5.4, h: 2.15, barDir: "bar", barGrouping: "clustered", chartColors: [HEX.gray, HEX.red],
  showLegend: true, legendPos: "b", showValue: false, valAxisHidden: true, ...CHART, catAxisLabelFontSize: 12, objectName: "chart-key-idea" });
s.addText("Illustration of this example, not measured data", { x: 0.45, y: 5.1, w: 5.4, h: 0.25, fontSize: 10, italic: true, color: HEX.muted, isTextBox: true, margin: 0 });
card(s, 6.05, 3.0, 3.5, 2.05, "blue", "What each method sends", [{ text: "Top-k sends A: ", bold: true }, { text: "the biggest change, so the bytes are wasted.", br: true }, { text: "FedCAST sends B: ", bold: true }, { text: "it computes exactly how much each update improves the shared picture." }], { headSize: 14, bodySize: 12.5 });
s.addNotes("This is the most important slide. The budget allows one update. Top-k picks A because it changed the most, but the coordinator already knew it, so the bytes are wasted. FedCAST computes the exact improvement of each update and picks B, the new hot spot. Bar lengths are an illustration of this example, not measured data.");

// 6 related work
s = content("Background", "Related Work and Gap", "Each field solves part of the problem, but not this combination");
const rw = [["Research area", "What it already gives us", "What is still missing"],
  ["Stream clustering (CluStream, DenStream)", "Small summaries of a data stream", "Only one device; no network cost"],
  ["Distributed / federated clustering (k-FED)", "Combine clusters from many devices", "Fixed schedules; no byte budget"],
  ["Communication-efficient learning (top-k)", "Send only the biggest changes", "Biggest is not the same as most useful"],
  ["Kafka for machine learning (Kafka-ML)", "Moves data between devices", "Used only as a pipe, not for correctness"]];
s.addTable(rw.map((r, i) => r.map(c => ({ text: c, options: { bold: i === 0, color: i === 0 ? HEX.blue : "1A1A1A", fill: { color: i === 0 ? "EEF2F6" : "FFFFFF" } } }))),
  { x: 0.45, y: 1.4, w: 9.1, colW: [3.0, 3.05, 3.05], fontSize: 12.5, border: { type: "solid", pt: 0.75, color: "B9C0C8" }, valign: "middle", rowH: 0.45, objectName: "table-related" });
note(s, 0.45, 4.45, 9.1, [{ text: "The gap we fill: ", options: { bold: true } }, { text: "decide what each device sends by its exact value to the shared model, under a hard byte budget, with Kafka guaranteeing nothing is lost or counted twice." }], 0.6);
s.addNotes("Each area gives one piece. Nobody decides what to send by its real value to the shared clustering, under a byte budget, with a reliable Kafka backbone. That combination is our contribution.");

// 7 research questions
s = content("Background", "Research Questions", "Four questions guide the study");
card(s, 0.45, 1.4, 4.45, 1.55, "blue", "1. Is value better than size?", "At the same byte budget, does sending by value beat sending the biggest change?", { headSize: 15, bodySize: 13.5 });
card(s, 5.1, 1.4, 4.45, 1.55, "gray", "2. How close to perfect?", "How close does FedCAST get to the best possible choice of updates?", { headSize: 15, bodySize: 13.5 });
card(s, 0.45, 3.15, 4.45, 1.55, "amber", "3. Does it hold up?", "With many dimensions, 100 devices, and a real task (spotting network attacks)?", { headSize: 15, bodySize: 13.5 });
card(s, 5.1, 3.15, 4.45, 1.55, "green", "4. Is the system reliable?", "On a real Kafka broker: crashes, outages, speed and memory on a laptop.", { headSize: 15, bodySize: 13.5 });
s.addNotes("Four questions: is value better than size, how close to the best possible choice, does it still work in harder cases, and is the Kafka system reliable. Each result slide answers one of these.");

// 8 how FedCAST works
pres.addSection({ title: "Method" });
s = content("Method", "How FedCAST Works", "Every second, each device runs four steps");
const steps = [["1  Summarize", "Group its readings into a few small summaries (micro-clusters).", "blue", C.accent1],
  ["2  Value each update", "Compute exactly how much each change would improve the shared picture.", "amber", C.accent2],
  ["3  Pick within budget", "Take the most valuable updates first, one at a time. Never send one that would hurt.", "green", C.accent3],
  ["4  Send small", "Pack each update into 8-bit numbers (about 4 times smaller) and send it over Kafka.", "red", C.accent4]];
steps.forEach(([h, b, t, col], i) => {
  const x = 0.45 + i * 2.33;
  card(s, x, 1.4, 2.05, 1.9, t, h, col, b, { headSize: 14, bodySize: 12.5 });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.07, y: 2.2, w: 0.24, h: 0.26, fill: { color: HEX.muted }, line: { color: HEX.muted }, objectName: `arrow-m-${i}` });
});
card(s, 0.45, 3.5, 4.45, 1.55, "gray", "The formula, in words", ["Value = how far the device's unsent data would move the coordinator's cluster centre, squared, divided by the cluster's size. ", { text: "Growth in place is worth 0.", bold: true }], { headSize: 14, bodySize: 12.5 });
card(s, 5.1, 3.5, 4.45, 1.55, "gray", "The budget is never broken", "A \"token bucket\" refills a few bytes every second; a device can only send what the bucket holds. A threshold adapts so the budget is used well.", { headSize: 14, bodySize: 12.5 });
s.addNotes("Explain the four steps simply: summarize, give each possible update a value, pick the most valuable ones that fit the budget, then send them in a compressed form. The token bucket is like a prepaid data balance that refills slowly.");

// 9 Kafka
s = content("Method", "Why Apache Kafka", "Kafka does part of the algorithm's work, not just delivery");
card(s, 0.45, 1.4, 2.95, 1.7, "blue", "Right order, exactly once", "Updates are keyed by device, so they stay in order. Sequence numbers make a repeated message harmless.", { headSize: 14, bodySize: 13 });
card(s, 3.53, 1.4, 2.95, 1.7, "amber", "Crash recovery", "The coordinator saves its state to a compacted log. After a crash it reloads it and continues where it stopped.", { headSize: 14, bodySize: 13 });
card(s, 6.61, 1.4, 2.95, 1.7, "green", "Latest model for everyone", "A compacted topic always holds the newest shared model, so a device that reconnects gets it at once.", { headSize: 14, bodySize: 13 });
stat(s, 0.45, 3.35, 4.45, 1.2, "gray", "Under 1 GB of RAM", C.text2, "broker + coordinator + all devices on one laptop", 22);
stat(s, 5.1, 3.35, 4.45, 1.2, "gray", "256 MB", C.text2, "Kafka memory (KRaft mode, no ZooKeeper)", 22);
s.addNotes("Kafka is required by the course and it does real work here: keeps updates in order and counted once, lets the coordinator recover after a crash, and always holds the newest shared model. It all runs on a normal laptop.");

// 10 setup
s = content("Method", "Experimental Setup", "Synthetic data with known changes, plus real data that changes naturally");
const setup = [["Data", "Size", "What it is for"],
  ["SynDrift (synthetic)", "60,000 points, 15 clusters, 10 to 256 numbers each", "Known new and moving clusters"],
  ["NSL-KDD, Shuttle, Pen-Digits, Letter", "11,000 to 60,000 records", "Real benchmarks, still and changing"],
  ["Intel Lab, Gas Sensor, CoverType", "54 sensors; 36 months; forest data", "Real data that changes on its own"]];
s.addTable(setup.map((r, i) => r.map(c => ({ text: c, options: { bold: i === 0, color: i === 0 ? HEX.blue : "1A1A1A", fill: { color: i === 0 ? "EEF2F6" : "FFFFFF" } } }))),
  { x: 0.45, y: 1.4, w: 9.1, colW: [3.0, 3.25, 2.85], fontSize: 12.5, border: { type: "solid", pt: 0.75, color: "B9C0C8" }, valign: "middle", rowH: 0.42, objectName: "table-setup" });
card(s, 0.45, 3.35, 4.45, 1.7, "blue", "Compared with", ["Top-k: send the biggest changes (the strongest baseline)", "Periodic-Δ: send every T seconds", "k-FED: one-shot federated clustering", "FedCAST-v3: our previous version"], { headSize: 14, bodySize: 12.5 });
card(s, 5.1, 3.35, 4.45, 1.7, "green", "Kept fair by", ["Same 8-bit compression and byte budgets for everyone", "5 random seeds per setting, paired statistical tests (Wilcoxon, Friedman)"], { headSize: 14, bodySize: 12.5 });
s.addNotes("We used synthetic data where we know exactly what changes, and real data that changes by itself. Every method gets the same compression and the same budget, and every comparison is repeated with 5 seeds and checked with statistical tests.");

// 11 result 1 selection
pres.addSection({ title: "Results" });
s = content("Results", "Result 1: Picking Updates", "FedCAST almost always picks the best possible updates");
s.addChart(pres.charts.BAR, [
  { name: "FedCAST-v4", labels: ["Send 1 update", "Send 2", "Send 4"], values: [100, 99, 96] },
  { name: "FedCAST-v3", labels: ["Send 1 update", "Send 2", "Send 4"], values: [98, 82, 53] },
  { name: "Top-k", labels: ["Send 1 update", "Send 2", "Send 4"], values: [38, 19, 7] },
], { x: 0.45, y: 1.35, w: 5.6, h: 3.75, barDir: "col", barGrouping: "clustered", chartColors: [HEX.blue, HEX.violet, HEX.amber],
  showLegend: true, legendPos: "t", showValue: true, dataLabelPosition: "outEnd", valAxisMaxVal: 110, valAxisMinVal: 0, valAxisMajorUnit: 25,
  showValAxisTitle: true, valAxisTitle: "Choices that were the best possible (%)", valAxisTitleFontSize: 10, valAxisTitleColor: HEX.muted, ...CHART, objectName: "chart-selection" });
stat(s, 6.25, 1.35, 3.3, 1.15, "blue", "99%", C.accent1, "of the best possible improvement, on average");
stat(s, 6.25, 2.65, 3.3, 1.15, "red", "19%", C.accent4, "of top-k's choices made the shared model worse");
card(s, 6.25, 3.95, 3.3, 1.15, "gray", "How to read it", "We froze 10,311 real moments, found the best choice by trying every option, and checked each method.", { headSize: 13, bodySize: 11.5 });
s.addNotes("At 10,311 real moments we stopped the devices and tried every possible choice to find the best one. FedCAST picked the best choice almost every time. Top-k often picked badly, and about one time in five its choice made things worse. This test also showed a flaw in our previous version v3, which we fixed in v4.");

// 12 result 2 head to head
s = content("Results", "Result 2: Head to Head", "FedCAST wins clearly when data changes, and ties when it doesn't");
s.addChart(pres.charts.BAR, [
  { name: "FedCAST-v4 better than top-k (%)", labels: ["Unchanging data", "Changing (SynDrift)", "Evolving real data", "Naturally changing real data", "All changing data"], values: [40, 96, 76, 87, 82.5] },
], { x: 0.45, y: 1.35, w: 5.6, h: 3.75, barDir: "bar", chartColors: [HEX.gray, HEX.blue, HEX.blue, HEX.blue, HEX.blue], showLegend: false,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "General", valAxisMaxVal: 100, valAxisMinVal: 0, valAxisMajorUnit: 25, ...CHART, objectName: "chart-paired" });
stat(s, 6.25, 1.35, 3.3, 1.15, "blue", "82.5%", C.accent1, "wins on changing data (p = 10⁻¹⁸)");
stat(s, 6.25, 2.65, 3.3, 1.15, "gray", "40%", C.text2, "on unchanging data: a tie, no real difference");
card(s, 6.25, 3.95, 3.3, 1.15, "gray", "How to read it", "Same data, budget and seed for both. 50% would be a coin flip.", { headSize: 13, bodySize: 11.5 });
s.addNotes("Each bar is the share of fair head-to-head tests FedCAST won against top-k. On changing data it wins 82.5 percent, which is extremely unlikely to be luck. On unchanging data it is a tie, which is what our theory predicts: when nothing changes, both methods pick the same updates.");

// 13 result 3 stress
s = content("Results", "Result 3: Harder Cases", "The advantage grows with more detail and holds with 100 devices");
s.addChart(pres.charts.BAR, [
  { name: "FedCAST-v4", labels: ["256 numbers per reading", "100 devices"], values: [1.002, 1.037] },
  { name: "Top-k", labels: ["256 numbers per reading", "100 devices"], values: [1.727, 1.073] },
], { x: 0.45, y: 1.35, w: 5.6, h: 3.75, barDir: "col", barGrouping: "clustered", chartColors: [HEX.blue, HEX.amber], showLegend: true, legendPos: "t",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", valAxisMinVal: 0, valAxisMaxVal: 2, valAxisMajorUnit: 0.5,
  showValAxisTitle: true, valAxisTitle: "Error vs sending everything (1.0 = perfect)", valAxisTitleFontSize: 10, valAxisTitleColor: HEX.muted, ...CHART, objectName: "chart-stress" });
stat(s, 6.25, 1.35, 3.3, 1.15, "blue", "88%", C.accent1, "wins with 64 and 256 numbers per reading");
stat(s, 6.25, 2.65, 3.3, 1.15, "green", "40 of 40", C.accent3, "wins with 100 devices");
card(s, 6.25, 3.95, 3.3, 1.15, "gray", "How to read it", "Bars at the tightest budget, same bytes for both. Lower is better.", { headSize: 13, bodySize: 11.5 });
s.addNotes("With more numbers per reading, every wasted update costs more bytes, so choosing well matters more. With 256 numbers, FedCAST is almost perfect while top-k is 73 percent worse than perfect, using the same bytes. With 100 devices, FedCAST won all 40 tests.");

// 14 result 4 task
s = content("Results", "Result 4: Spotting Attacks", "On network-intrusion data, FedCAST finds attacks better at the smallest budget");
s.addChart(pres.charts.BAR, [
  { name: "FedCAST-v4", labels: ["NSL-KDD", "NSL-KDD, changing"], values: [0.902, 0.893] },
  { name: "Top-k", labels: ["NSL-KDD", "NSL-KDD, changing"], values: [0.785, 0.783] },
], { x: 0.45, y: 1.35, w: 5.6, h: 3.75, barDir: "col", barGrouping: "clustered", chartColors: [HEX.blue, HEX.amber], showLegend: true, legendPos: "t",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.25,
  showValAxisTitle: true, valAxisTitle: "Attack-detection F1 (higher is better)", valAxisTitleFontSize: 10, valAxisTitleColor: HEX.muted, ...CHART, objectName: "chart-f1" });
stat(s, 6.25, 1.35, 3.3, 1.15, "blue", "0.90 vs 0.79", C.accent1, "attack-detection score at the smallest budget", 24);
card(s, 6.25, 2.65, 3.3, 1.15, "amber", "With more bytes", "All methods reach about 0.89 to 0.92, so the gain is at tight budgets.", { headSize: 13, bodySize: 11.5 });
card(s, 6.25, 3.95, 3.3, 1.15, "gray", "How to read it", "A point counts as an attack if its cluster is mostly attacks. F1 combines hits and false alarms.", { headSize: 13, bodySize: 11.5 });
s.addNotes("This is a real task: finding network attacks. When the budget is very small, FedCAST finds attacks better, 0.90 against 0.79. With a bigger budget everyone does about equally well, so the advantage is mainly when bytes are scarce.");

// 15 result 5 kafka
s = content("Results", "Result 5: Kafka Reliability", "Crashes and outages lose nothing, and the system stays fast");
s.addChart(pres.charts.LINE, [
  { name: "FedCAST", labels: ["5", "10", "20", "50"], values: [33, 30, 38, 33] },
  { name: "Sending raw data", labels: ["5", "10", "20", "50"], values: [129, 112, 113, 140] },
], { x: 0.45, y: 1.35, w: 5.6, h: 3.75, chartColors: [HEX.blue, HEX.gray], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 8,
  showLegend: true, legendPos: "t", showValue: true, dataLabelPosition: "t", valAxisMinVal: 0, valAxisMaxVal: 160, valAxisMajorUnit: 40,
  showValAxisTitle: true, valAxisTitle: "Typical delay (milliseconds)", valAxisTitleFontSize: 10, valAxisTitleColor: HEX.muted,
  showCatAxisTitle: true, catAxisTitle: "Number of devices", catAxisTitleFontSize: 10, catAxisTitleColor: HEX.muted, ...CHART, objectName: "chart-latency" });
stat(s, 6.25, 1.35, 3.3, 1.15, "blue", "1.11 s", C.accent1, "to recover after the coordinator was killed, with identical state");
stat(s, 6.25, 2.65, 3.3, 1.15, "green", "0 of 758", C.accent3, "updates lost while Kafka was off for 22 seconds");
stat(s, 6.25, 3.95, 3.3, 1.15, "gray", "765 MB", C.text2, "total memory with 50 devices", 24);
s.addNotes("We killed the coordinator on purpose: it came back in about one second with exactly the same state as one that never crashed. We switched Kafka off for 22 seconds: nothing was lost. Delay stays around 30 to 38 milliseconds from 5 to 50 devices, about three to four times faster than sending raw data.");

// 16 result 6 deployment
s = content("Results", "Result 6: Real Deployment", "With every device in its own container, the results hold end to end");
const dep = [["Data", "FedCAST-v4", "FedCAST-v3", "Top-k", "Periodic-Δ"],
  ["SynDrift", "1.005 (33 kB)", "1.006 (36 kB)", "1.019 (41 kB)", "1.154 (30 kB)"],
  ["Intel Lab sensors", "1.075 (34 kB)", "1.091 (35 kB)", "1.188 (38 kB)", "2.547 (20 kB)"]];
s.addTable(dep.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || (j === 1 && i > 0), color: i === 0 ? HEX.blue : (j === 1 ? HEX.blue : "1A1A1A"), fill: { color: i === 0 ? "EEF2F6" : "FFFFFF" } } }))),
  { x: 0.45, y: 1.4, w: 9.1, colW: [2.1, 1.75, 1.75, 1.75, 1.75], fontSize: 13, border: { type: "solid", pt: 0.75, color: "B9C0C8" }, valign: "middle", rowH: 0.5, objectName: "table-deploy" });
card(s, 0.45, 3.15, 4.45, 1.9, "blue", "What we ran", "10 devices, each in its own Docker container with real network connections, on links from fast office (100 Mbit/s) to poor rural (128 kbit/s), plus a real Kafka broker.", { headSize: 14, bodySize: 12.5 });
card(s, 5.1, 3.15, 4.45, 1.9, "gray", "How to read it", ["Error compared with sending everything (1.0 = perfect), with total bytes sent in brackets. ", { text: "Lower is better. All updates arrived, with zero errors.", bold: true }], { headSize: 14, bodySize: 12.5 });
s.addNotes("To make sure this is not only a simulation, each device ran in its own container with real network limits. On the Intel Lab sensor data FedCAST got closest to perfect while sending the fewest bytes among the accurate methods.");

// 17 limits
pres.addSection({ title: "Closing" });
s = content("Closing", "Where FedCAST Falls Short", "FedCAST is not the best in every situation");
card(s, 0.45, 1.4, 4.45, 1.55, "red", "Unchanging data", "When nothing changes, top-k is just as good (40% wins, no real difference).", { headSize: 14, bodySize: 13 });
card(s, 5.1, 1.4, 4.45, 1.55, "red", "Overall ranking", "Ranked over all budgets together, FedCAST comes first but is not statistically separated from top-k.", { headSize: 14, bodySize: 13 });
card(s, 0.45, 3.15, 4.45, 1.55, "amber", "Very smallest budgets", "One-shot k-FED uses fewer bytes on some static data sets (Gas, Letter, Pen-Digits).", { headSize: 14, bodySize: 13 });
card(s, 5.1, 3.15, 4.45, 1.55, "amber", "Scope of the tests", "The number of clusters is known in advance; containers had bandwidth limits but no real wireless delay or loss.", { headSize: 14, bodySize: 13 });
s.addNotes("Be honest: on data that does not change it is a tie; over all budgets mixed together the ranking test cannot separate us from top-k; k-FED is cheaper at the very smallest budgets; and our tests assume the number of groups is known and used simulated wireless delay.");

// 18 conclusion
s = content("Closing", "Conclusion", "Send what the shared model needs, not what changed most");
card(s, 0.45, 1.4, 2.95, 2.25, "blue", "What we learned", ["The value of an update can be computed exactly on the device.", "The biggest change is often worthless, and sometimes harmful."], { headSize: 15, bodySize: 13 });
card(s, 3.53, 1.4, 2.95, 2.25, "green", "What we built", ["FedCAST: picks updates by value within a hard byte budget.", "A Kafka system that loses nothing in crashes or outages.", "An IEEE paper and a live results dashboard."], { headSize: 15, bodySize: 13 });
card(s, 6.61, 1.4, 2.95, 2.25, "amber", "What comes next", ["Unknown number of clusters.", "Privacy (differential privacy).", "Real devices over real Wi-Fi and mobile links."], { headSize: 15, bodySize: 13 });
note(s, 0.45, 3.9, 9.1, [{ text: "Take-home message: ", options: { bold: true } }, { text: "on a small data budget, ask how much an update helps, not how much it changed." }], 0.5);
s.addNotes("Summarize in three parts: what we learned, what we built, what comes next. End with the take-home message: ask how much an update helps, not how much it changed.");

// 19 references
s = content("Closing", "References", "Key works this project builds on");
const refs = [
  "[1] C. C. Aggarwal et al., \"A framework for clustering evolving data streams,\" VLDB, 2003.",
  "[2] F. Cao et al., \"Density-based clustering over an evolving data stream with noise,\" SIAM SDM, 2006.",
  "[3] D. K. Dennis, T. Li, V. Smith, \"Heterogeneity for the win: one-shot federated clustering,\" ICML, 2021.",
  "[4] A. F. Aji, K. Heafield, \"Sparse communication for distributed gradient descent,\" EMNLP, 2017.",
  "[5] S. P. Karimireddy et al., \"Error feedback fixes SignSGD and other gradient compression schemes,\" ICML, 2019.",
  "[6] D. Alistarh et al., \"QSGD: communication-efficient SGD via gradient quantization and encoding,\" NeurIPS, 2017.",
  "[7] J. Kreps, N. Narkhede, J. Rao, \"Kafka: a distributed messaging system for log processing,\" NetDB, 2011.",
  "[8] C. Martín et al., \"Kafka-ML: connecting the data stream with ML/AI frameworks,\" FGCS, 2022.",
  "[9] M. Tavallaee et al., \"A detailed analysis of the KDD CUP 99 data set,\" IEEE CISDA, 2009.",
  "[10] A. Vergara et al., \"Chemical gas sensor drift compensation using classifier ensembles,\" Sens. Actuators B, 2012.",
  "[11] J. Demšar, \"Statistical comparisons of classifiers over multiple data sets,\" JMLR, 2006.",
];
s.addText(refs.map((r, i) => ({ text: r, options: { breakLine: i < refs.length - 1, paraSpaceAfter: 3 } })),
  { x: 0.45, y: 1.35, w: 9.1, h: 3.8, fontSize: 11.5, color: C.text1, valign: "top", isTextBox: true, margin: 0 });
s.addNotes("The main works we build on: stream clustering, federated clustering, communication-efficient learning, and Kafka.");

(async () => {
  const out = "/tmp/claude-0/-home-user-playra/4ff7dc0a-bb0c-5b95-a9aa-2dbbccce92c9/scratchpad/deck/FedCAST_presentation.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})();
