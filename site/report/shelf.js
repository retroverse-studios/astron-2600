// The saved reports. They are kept in this browser's own storage and nowhere
// else. A report is its dates and the name it was given: the words are worked
// out again each time. An archive is a file of them, with the words written
// out too, so that it can be read without this page.
export const MOST = 60;                 // letters in a name

const clean = (r) => ({ id: r.id, dates: r.dates, name: r.name, saved: r.saved, ...(r.who ? { who: r.who } : {}) });

export function read(box, key) {        // the newest first
  try {
    const list = JSON.parse(box.getItem(key) || "[]");
    return Array.isArray(list) ? list : [];
  } catch { return []; }
}
const write = (box, key, list) => box.setItem(key, JSON.stringify(list));

// Save a report. One with an id takes the place of the one there. It throws if the browser will not store it.
export function put(box, key, report) {
  const list = read(box, key), at = list.findIndex((r) => r.id === report.id);
  const r = clean({ ...report, name: String(report.name || "").trim().slice(0, MOST), saved: report.saved || new Date().toISOString(),
    id: report.id || Date.now().toString(36) + Math.random().toString(36).slice(2, 8) });
  if (at < 0) list.unshift(r); else list[at] = r;
  write(box, key, list);
  return r;
}

export function take(box, key, id) {    // delete one, and give it back in case it is wanted
  const list = read(box, key), at = list.findIndex((r) => r.id === id);
  if (at < 0) return null;
  const [gone] = list.splice(at, 1);
  write(box, key, list);
  return { ...gone, at };
}
export function back(box, key, gone) {
  const list = read(box, key);
  list.splice(gone.at, 0, clean(gone));
  write(box, key, list);
}

export const pack = (kind, list, words) =>
  JSON.stringify({ kind, version: 1, made: new Date().toISOString(), reports: list.map((r) => ({ ...clean(r), report: words(r) })) }, null, 1);

// Add an archive's reports to the shelf. Those already there are left as they are.
export function merge(box, key, text, valid) {
  const file = JSON.parse(text);
  if (!file || !Array.isArray(file.reports)) throw new Error("not an archive");
  const list = read(box, key), have = new Set(list.map((r) => r.id)), n = { added: 0, had: 0, bad: 0 };
  for (const r of file.reports) {
    if (!r || typeof r.id !== "string" || !Array.isArray(r.dates) || r.dates.length < 1 || r.dates.length > 2 || !valid(r.dates, r)) n.bad++;
    else if (have.has(r.id)) n.had++;
    else {
      list.push(clean({ id: r.id.slice(0, 40), dates: r.dates, name: String(r.name || "").slice(0, MOST), who: r.who,
        saved: isNaN(Date.parse(r.saved)) ? new Date().toISOString() : r.saved }));
      have.add(r.id);
      n.added++;
    }
  }
  list.sort((a, b) => (a.saved < b.saved ? 1 : -1));
  write(box, key, list);
  return n;
}
