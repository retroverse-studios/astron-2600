// The cartridge's sums, in the browser: tools/model.py, sky.py, chart.py and
// pairs.py are the same thing in Python, and tests/test_report.mjs checks that
// the two agree. Every number is a whole number, as on the console.
import D from "./data.js";

const TURN = 65536, BLOCK = 5844, CUM = [0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335];
const mod = (a, n) => ((a % n) + n) % n;
export const { signs: SIGNS, bodies: BODIES } = D;
const titled = (s) => s[0] + s.slice(1).toLowerCase();
export const signName = (i) => titled(D.signs[i]);
export const bodyName = (i) => (i < 2 ? "the " : "") + titled(D.bodies[i]);

// "19870714" as [1987, 7, 14], or null if there was no such day, or it is not in the cartridge
export function parse(text) {
  if (!/^\d{8}$/.test(text)) return null;
  const y = +text.slice(0, 4), m = +text.slice(4, 6), d = +text.slice(6);
  if (y < 1900 || y > 2099 || m < 1 || m > 12 || d < 1) return null;
  const leap = y % 4 === 0 && y !== 1900;
  return d <= (m === 2 ? 28 + leap : [4, 6, 9, 11].includes(m) ? 30 : 31) ? [y, m, d] : null;
}

function dayOf(y, m, d) {               // [block of 16 years, day in it]
  const n = y - 1900, k = n % 16;
  let day = k * 365 + ((k + 3) >> 2) + CUM[m - 1] + d - 1;
  if (k % 4 && m > 2) day -= 1;
  if (n === 0 && m < 3) day += 1;
  return [n >> 4, day];
}

const CHANGES = Object.fromEntries(Object.entries(D.moves).map(([body, [sign, gaps]]) => {
  let at = 0;
  return [body, [sign, [...gaps].map((v) => [at += Math.abs(v), Math.sign(v)])]];
}));

function signOf(body, b, n) {           // [sign as the day starts, the step it takes that day]
  const day = b * BLOCK + n - 1;
  let [sign, list] = CHANGES[body], step = 0;
  for (const [at, s] of list) {
    if (at > day) break;
    if (at === day) step = s;
    else sign = mod(sign + s, 12);
  }
  return [sign, step];
}

function sine(angle) {
  const i = (angle >> 6) & 255;
  return [D.sine[angle & 0x4000 ? 255 - i : i], (angle & 0x8000) !== 0];
}
function wave(k, angle, to) {
  const [s, neg] = sine(angle), v = (k * s) >> 4;
  return mod(neg ? to - v : to + v, TURN);
}
function mean(row, b, n) {
  const [at, block, day] = D.rows[row];
  return mod(at + b * block + Math.floor(n * day / 256), TURN);
}
function swing(body, row, b, n) {
  const [w, k] = D.orbits[body], m = mod(mean(row, b, n) - w, TURN);
  let a = m;
  for (let i = 0; i < 4; i++) a = wave(k, a, m);
  return mod(a + w, TURN);
}
function arctan(x, y) {
  const a = Math.abs(x), b = Math.abs(y);
  let big = Math.max(a, b), small = Math.min(a, b);
  while (big < 0x4000) { big *= 2; small *= 2; }
  big >>= 7; small >>= 7;
  let r = D.atan[Math.min(127, Math.floor(small * 128 / big))] << 5;
  if (b > a) r = 0x4000 - r;
  if (x < 0) r = 0x8000 - r;
  return mod(y < 0 ? -r : r, TURN);
}
function angle(body, b, n) {
  if (body === "MOON") {
    const [l, m, d] = [1, 2, 3].map((r) => mean(r, b, n));
    return wave(D.waves[2], d, wave(D.waves[1], mod(d - m, TURN), wave(D.waves[0], m, l)));
  }
  const [, , size, sun, x0, y0] = D.orbits[body];
  let x = x0, y = y0;
  for (const [k, a] of [[size, swing(body, D.bodies.indexOf(body) + 2, b, n)], [sun, swing("SUN", 0, b, n)]]) {
    let [v, neg] = sine(a);
    y += neg ? -k * v : k * v;
    [v, neg] = sine(mod(a + 0x4000, TURN));
    x += neg ? -k * v : k * v;
  }
  return arctan(x, y);
}

function sun(y, m, d) {
  const now = (m + 9) % 12, day = D.first[m - 1] + +D.sunDays[(y - 1900) * 12 + m - 1];
  if (d === day) return [mod(now - 1, 12), 1, now * 6];
  if (d > day) return [now, 0, now * 6 + 1 + Math.floor((d - day - 1) / 6)];
  return [mod(now - 1, 12), 0, mod(now * 6 - 1 - Math.floor((day - d - 1) / 6), 72)];
}

// For the ten: [the sign as the day starts, the step it takes that day, its place on the wheel, 0-71]
export function sky(y, m, d) {
  const [b, n] = dayOf(y, m, d);
  return D.bodies.map((body, i) => {
    if (!i) return sun(y, m, d);
    const [sign, step] = signOf(body, b, n);
    let stop = Math.floor(angle(body, b, n) * 9 / 8192);
    const got = Math.floor(stop / 6);
    if (got !== sign && !(step && got === mod(sign + step, 12))) stop = sign * 6 + (mod(stop - sign * 6, 72) < 36 ? 5 : 0);
    return [sign, step, stop];
  });
}

// ---------------------------------------------------------------- the wheel: 74 rows of 96 dots
const corner = (ring, stop) => [44 + D.across[ring][stop], 39 + D.across[ring][(stop + 18) % 72]];
export const base = () => D.base.map((r) => [...r].flatMap((c) => { const v = parseInt(c, 16); return [v >> 3 & 1, v >> 2 & 1, v >> 1 & 1, v & 1]; }));

function place(stop, taken) {
  for (let k = 0; k < 36; k++) for (const s of k ? [mod(stop + k, 72), mod(stop - k, 72)] : [stop]) for (let ring = 0; ring < 3; ring++) {
    const [x, y] = corner(ring, s);
    if (taken.every(([a, b]) => Math.abs(x - a) > 7 || Math.abs(y - b) > 6)) return [x, y];
  }
  return null;
}
export function wheel(stops) {
  const g = base(), taken = [];
  stops.forEach((s, i) => {
    const at = place(s, taken);
    taken.push(at);
    D.pics[D.bodies[i]].forEach((row, r) => [...row].forEach((c, k) => { if (c === "#") g[at[1] - 6 + r][at[0] + k] ^= 1; }));
  });
  return g;
}
export const symbol = (i) => D.pics[D.bodies[i]];

// ---------------------------------------------------------------- the words. voice: 0 warm, 1 plain
export const reading = (voice, body, sign) => D.intro[voice][body] + " " + (body < 5 ? D.own[voice][body] : D.shared[voice])[sign];

// Two people: five pairs, and what they add up to
export function pairs(voice, one, two) {
  const count = [0, 0, 0];
  const list = [0, 1, 2, 3, 4].map((i) => {
    const a = Math.floor(one[i][2] / 6), b = Math.floor(two[i][2] / 6), d = mod(b - a, 12), r = Math.min(d, 12 - d);
    count[D.relations[r][1]] += 1;
    return { body: i, signs: [a, b], name: D.relations[r][0], words: D.pairWords[voice][i][r] };
  });
  const most = count.findIndex((n) => n >= 3), k = most < 0 ? 3 : most;
  return { list, count, name: D.totals[k], words: D.totalWords[voice][k] };
}
