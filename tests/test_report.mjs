// The web page's report against the cartridge's Python: signs, places, pictures and words.
//   node tests/test_report.mjs [HOW MANY DATES]
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { sky, parse, wheel, reading, pairs } from "../site/report/sky.js";
import { pack as makeLink, unpack } from "../site/report/link.js";
import { put, take, read, merge, pack, MOST } from "../site/report/shelf.js";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const cases = JSON.parse(execFileSync("python3", ["tools/web_data.py", "--cases", process.argv[2] || "2000"], { cwd: root, maxBuffer: 1 << 28 }));
const wrong = { sky: [], words: [], chart: [], pairs: [] }, same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const hexed = (g) => g.map((r) => { let s = ""; for (let x = 0; x < 96; x += 4) s += (r[x] * 8 + r[x + 1] * 4 + r[x + 2] * 2 + r[x + 3]).toString(16); return s; });
for (const c of cases) {
  const s = sky(...parse(c.date));
  if (!same(s, c.sky)) wrong.sky.push(c.date);
  for (const v of [0, 1]) if (!same(s.map((b, i) => reading(v, i, b[0]).toUpperCase()), c.words[v])) wrong.words.push(c.date);
  if (c.chart && !same(hexed(wheel(s.map((b) => b[2]))), c.chart)) wrong.chart.push(c.date);
  const both = [0, 1].flatMap((v) => { const p = pairs(v, sky(...parse(c.with)), s); if (!same(p.count, c.count)) wrong.pairs.push(c.date); return [...p.list, p].map((x) => [x.name.toUpperCase(), x.words.toUpperCase()]); });
  if (!same(both, c.pairs)) wrong.pairs.push(c.date);
}
let ok = true;
const say = (good, text) => { ok &&= good; console.log((good ? "  ok    " : "  FAIL  ") + text); };
for (const [k, w] of Object.entries(wrong)) say(!w.length, `${k} on ${k === "chart" ? 40 : cases.length} dates ${w.slice(0, 3)}`);
say(["19870231", "18991231", "21000101", "19000229", "1987071", "abcdefgh", "20001301"].every((t) => !parse(t)) && parse("20000229"), "days that never were are refused");

// the links, against tools/qr.py
const made = JSON.parse(execFileSync("python3", ["-c", `
import json, random, sys
sys.path.insert(0, "tools")
import qr
r = random.Random(7)
out = []
for i in range(400):
    dates = ["%d%02d%02d" % (r.randrange(1900, 2100), r.randrange(1, 13), r.randrange(1, 29)) for _ in range(1 + i % 2)]
    key = [r.randrange(10) for _ in range(3)]
    out.append([dates, key, qr.message("".join(dates), key)])
print(json.dumps(out))`], { cwd: root }));
say(made.every(([dates, key, text]) => makeLink(dates, key) === text && same(unpack(text), dates)), `${made.length} links are scrambled as the cartridge does it, and come back`);
say(new Set(Array.from({ length: 50 }, () => makeLink(["19870714"]))).size > 40, "a link is another one each time");
say(["", "19870714", "1987071419620204", "1234567890", "main", "1".repeat(20)].every((t) => !unpack(t)), "what is not a link is refused");

// the shelf, with a stand-in for the browser's storage
const box = { m: {}, getItem(k) { return this.m[k] ?? null; }, setItem(k, v) { this.m[k] = String(v); } }, valid = (d) => d.every(parse);
const a = put(box, "t", { dates: ["19870714"], name: "Ada" }), b = put(box, "t", { dates: ["19620204", "19870714"], name: "" });
say(same(read(box, "t").map((r) => r.id), [b.id, a.id]) && a.id !== b.id, "saved reports are listed, the newest first");
put(box, "t", { ...a, name: "Ada L" });
say(read(box, "t").length === 2 && read(box, "t").find((r) => r.id === a.id).name === "Ada L", "saving again changes the one there");
const file = pack("t", read(box, "t"), (r) => "words for " + r.dates);
say(take(box, "t", a.id) && read(box, "t").length === 1, "one is deleted");
say(same(merge(box, "t", file, valid), { added: 1, had: 1, bad: 0 }) && read(box, "t").length === 2, "the archive brings it back, and nothing twice");
const evil = JSON.stringify({ reports: [{ id: 5, dates: ["19870714"] }, { id: "x", dates: ["99999999"] }, { id: "y", dates: ["19870714"], name: "n".repeat(500), extra: "<b>" }, null] });
const got = merge(box, "t", evil, valid), y = read(box, "t").find((r) => r.id === "y");
say(got.added === 1 && got.bad === 3 && y.name.length <= MOST && !("extra" in y), "an archive's bad lines are left out");
let threw = 0;
for (const t of ["not a file", "{}", "[]"]) try { merge(box, "t", t, valid); } catch { threw++; }
say(threw === 3, "a file that is not an archive is refused");
box.m.t = "broken{";
say(read(box, "t").length === 0, "storage that cannot be read is an empty shelf");
process.exit(ok ? 0 : 1);
