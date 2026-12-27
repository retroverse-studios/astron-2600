// report.html: the dates after the # become the cartridge's report, and reports are kept on a shelf in the browser.
import { parse, sky, wheel, base, symbol, reading, pairs, signName, bodyName } from "./sky.js";
import * as shelf from "./shelf.js";
import { pack, unpack } from "./link.js";

const KEY = "astron-2600-reports", $ = (id) => document.getElementById(id);
const MONTHS = "January February March April May June July August September October November December".split(" ");
// the cartridge's colour for each sign, as a television shows it
const HUE = ["#f29a9a", "#f0a878", "#ecbc70", "#eed878", "#c0d878", "#9cdc94", "#84dcb8", "#84d8e4", "#94c4fa", "#aeaefa", "#caa8f4", "#ec9cdc"];
const said = ([y, m, d]) => `${d} ${MONTHS[m - 1]} ${y}`, cap = (s) => s[0].toUpperCase() + s.slice(1);
const dates = (r) => r.dates.map((t) => said(parse(t))).join(" and ");
const valid = (list) => list.every((t) => typeof t === "string" && parse(t));

let box = null, shown = null, voice = 0;     // shown: { id, dates, name }
try { box = window.localStorage; } catch { /* a browser may refuse */ }

function el(tag, text, props) {             // text is always text: a name may hold anything
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  return Object.assign(e, props);
}
function tell(text, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(text));
  if (label) n.append(Object.assign(el("button", label, { type: "button", className: "btn" }), { onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}

// ---------------------------------------------------------------- the report
function dots(canvas, rows, colour) {
  canvas.width = rows[0].length;
  canvas.height = rows.length;
  const c = canvas.getContext("2d");
  rows.forEach((row, y) => [...row].forEach((v, x) => { const k = colour(v, x, y); if (k) { c.fillStyle = k; c.fillRect(x, y, 1, 1); } }));
}
function part(body, heading, words, hue, also) {
  const p = el("section", "", { className: "part" }), c = el("canvas"), d = el("div"), h = el("h2", heading);
  c.setAttribute("aria-hidden", "true");
  if (body !== null) { dots(c, symbol(body), (v) => v === "#" && hue); p.append(c, d); } else { p.classList.add("whole"); d.style.gridColumn = "1/-1"; p.append(d); }
  h.style.color = hue || "";
  d.append(h, el("p", words));
  if (also) d.append(el("p", also, { className: "also" }));
  return p;
}

// The parts of a report: [body or null, heading, words, colour, a line under it]
function parts(list, v) {
  const [one, two] = list.map((t) => sky(...parse(t)));
  if (!two) return one.map(([sign, step], i) => [i, cap(bodyName(i)) + " in " + signName(sign), reading(v, i, sign), HUE[sign],
    step ? `It moved into ${signName((sign + step + 12) % 12)} that day, so you may like to read that one as well.` : ""]);
  const p = pairs(v, one, two);
  return [...p.list.map((x) => [x.body, cap(bodyName(x.body)) + ": " + x.name.toLowerCase(), x.words, HUE[x.signs[0]], `${signName(x.signs[0])} and ${signName(x.signs[1])}`]),
    [null, "All together: " + p.name.toLowerCase(), p.words, "", `Easy ${p.count[0]}, sparks ${p.count[1]}, odd ${p.count[2]}`]];
}
const written = (r) => [0, 1].map((v) => ({ voice: ["kind", "plain"][v], parts: parts(r.dates, v).map(([, title, words, , also]) => ({ title, words, ...(also ? { also } : {}) })) }));

function draw() {
  const r = shown;
  $("report").hidden = !r;
  if (!r) return;
  const two = r.dates.length === 2, skies = r.dates.map((t) => sky(...parse(t)));
  $("kind").textContent = two ? "Two birthdays, one wheel" : "The sky on the day you were born";
  $("title").textContent = r.name || dates(r);
  $("when").textContent = r.name ? dates(r) : "";
  document.title = `${r.name || dates(r)}: ASTRON for the Atari 2600`;
  $("name").value = r.name || "";
  $("sharing").hidden = $("copying").hidden = false;
  $("copied").textContent = "";
  $("big").href = "https://astron.retroverse.studio/app/#" + pack(r.dates);
  $("asks").textContent = two ? "It opens the ASTRON app, and takes both birthdays with it. It will ask where each of you was born, and the time if you know it." : "It opens the ASTRON app, and takes the birthday with it. It will ask where you were born, and the time if you know it.";
  const lines = base(), show = two ? null : wheel(skies[0].map((s) => s[2]));
  dots($("wheel"), show || lines, (v, x, y) => v && (show && !lines[y][x] ? "#ffe9a0" : "#8c84d8"));
  $("wheel").setAttribute("aria-label", two ? "The wheel of twelve signs" : "The wheel of twelve signs, with the Sun, the Moon and eight planets in their places");
  if (two) line($("wheel"), skies);
  $("parts").replaceChildren(...parts(r.dates, voice).map((p) => part(...p)));
  document.querySelectorAll("[data-voice]").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.voice === voice)));
}
// two people: a line for each pair, as the cartridge's view of all five
function line(canvas, [one, two]) {
  const c = canvas.getContext("2d");
  const at = (stop) => { const a = Math.PI * (180 + stop * 5 + 2.5) / 180; return [48 + 24 * Math.cos(a), 37 - 24 * Math.sin(a)]; };
  for (let i = 0; i < 5; i++) {
    const [x, y] = at(one[i][2]), [x2, y2] = at(two[i][2]), n = Math.max(1, Math.ceil(Math.max(Math.abs(x2 - x), Math.abs(y2 - y))));
    c.fillStyle = HUE[Math.floor(one[i][2] / 6)];
    for (let k = 0; k <= n; k++) c.fillRect(Math.floor(x + (x2 - x) * k / n), Math.floor(y + (y2 - y) * k / n), 1, 1);
  }
}

// ---------------------------------------------------------------- the shelf
function stock() {
  const list = box ? shelf.read(box, KEY).filter((r) => r && Array.isArray(r.dates) && valid(r.dates)) : [];
  $("none").hidden = list.length > 0;
  $("export").disabled = !list.length;
  $("list").replaceChildren(...list.map((r) => {
    const li = el("li"), d = el("div"), a = el("a", r.name || dates(r), { href: "#" + r.dates.join("") });
    a.onclick = (e) => { e.preventDefault(); open(r); };
    d.append(a, el("small", (r.name ? dates(r) + ". " : "") + "Saved " + new Date(r.saved).toLocaleDateString()));
    const b = el("button", "Delete", { type: "button", className: "btn" });
    b.setAttribute("aria-label", "Delete " + (r.name || dates(r)));
    b.onclick = () => {
      const gone = shelf.take(box, KEY, r.id);
      if (shown && shown.id === r.id) shown.id = null;
      stock();
      if (gone) tell(`Deleted ${r.name || dates(r)}.`, "Undo", () => { shelf.back(box, KEY, gone); if (shown && !shown.id && String(shown.dates) === String(r.dates)) shown.id = r.id; stock(); });
    };
    li.append(d, b);
    return li;
  }));
  return list;
}
function open(r) {
  shown = { ...r };
  history.pushState({ dates: r.dates }, "", here());
  $("notice").hidden = true;
  draw();
  scrollTo(0, 0);
  $("title").focus({ preventScroll: true });
}
// The address bar does not keep a reading: it is taken out of the link, and the browser
// remembers it for this page's back button and for loading it again.
const here = () => location.pathname + location.search;
function arrive() {
  const t = location.hash.slice(1), got = unpack(t);
  if (t && !got && !/^[0-9A-Z]{8,}$/.test(t)) return;           // a place on this page
  if (got) history.replaceState({ dates: got }, "", here());
  const r = got || !t ? history.state : null;
  shown = null;
  $("notice").hidden = true;
  if (r && Array.isArray(r.dates) && valid(r.dates)) shown = (box && shelf.read(box, KEY).find((s) => s && String(s.dates) === String(r.dates))) || { id: null, name: "", ...r };
  else if (t) tell("That link does not hold a reading. Part of it may be missing.");
  draw();
}

$("keep").onsubmit = (e) => {
  e.preventDefault();
  try {
    shown = shelf.put(box, KEY, { ...shown, name: $("name").value });
    draw();
    stock();
    tell("Saved on this device.");
  } catch { tell("This browser will not store anything for this page, so the report cannot be saved. You can still print it, or copy the link."); }
};
$("print").onclick = () => print();
document.querySelectorAll("[data-voice]").forEach((b) => { b.onclick = () => { voice = +b.dataset.voice; draw(); }; });
$("dates").onsubmit = (e) => {
  e.preventDefault();
  const list = [$("one").value, $("two").value].filter(Boolean).map((t) => t.replaceAll("-", ""));
  if (!list.length || !valid(list)) return tell("Those dates are outside the cartridge's, which go from 1900 to 2099.");
  open({ id: null, dates: list, name: "" });
};
$("export").onclick = () => {
  const list = stock(), a = el("a", "", { download: `astron-reports-${new Date().toISOString().slice(0, 10)}.json` });
  a.href = URL.createObjectURL(new Blob([shelf.pack(KEY, list, written)], { type: "application/json" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = shelf.merge(box, KEY, await f.text(), valid);
    stock();
    tell(`${n.added} added` + (n.had ? `, ${n.had} already here` : "") + (n.bad ? `, ${n.bad} could not be read` : "") + ".");
  } catch { tell("That file is not an archive from this page, or the browser will not store it. Nothing was changed."); }
};
addEventListener("hashchange", arrive);
addEventListener("popstate", arrive);
arrive();
stock();

$("copy").addEventListener("click", () => {
  const link = location.origin + location.pathname + new URL($("big").href).hash;
  const say = (t) => { $("copied").textContent = t; };
  if (!navigator.clipboard) return say("Copy this: " + link);
  navigator.clipboard.writeText(link).then(() => say("Copied."), () => say("Copy this: " + link));
});
