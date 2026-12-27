// What a link holds after the #: one birthday or two, scrambled as tools/qr.py
// and the cartridge do it. Three digits picked by chance go first. Then each
// has the scrambled one before it and the one three before added, and the tens
// are dropped. This keeps a link from being read at a glance. It is not a lock:
// whoever has the link can open it.
const chance = () => [...crypto.getRandomValues(new Uint8Array(3))].map((v) => v % 10);

export function pack(dates, key = chance()) {
  const out = [...key];
  for (const d of dates.join("")) out.push((+d + out.at(-1) + out.at(-3)) % 10);
  return out.join("");
}

export function unpack(text) {              // the dates, or null if it is not a link's
  if (!/^\d{11}(\d{8})?$/.test(text)) return null;
  const c = [...text].map(Number);
  return c.slice(3).map((d, i) => (d - c[i + 2] - c[i] + 20) % 10).join("").match(/.{8}/g);
}
