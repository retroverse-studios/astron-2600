// The whole sky, 1900 to 2099, from the ASTRON app's own engine (its Swiss
// Ephemeris), for tools/fit_sky.py and tools/check_sky.py.
//   node tools/sky_app.mjs build/sky.bin
// Ten bodies in turn; for each, its place in degrees at midnight and at noon
// (Universal Time) of every day from 1 January 1900, as 64-bit numbers.
// Needs the app's repository, built, beside this one.
import fs from 'fs';
import * as sweph from '../../astrology/packages/core/dist/ephemeris/sweph-provider.js';
const P = Object.values(sweph).find((v) => typeof v === 'function' && v.prototype?.bodyPosition);
const p = new P();
const BODIES = ['sun', 'moon', 'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto'];
const start = p.julianDayUt(new Date(Date.UTC(1900, 0, 1))), HALVES = 73049 * 2 + 2;
const out = new Float64Array(BODIES.length * HALVES);
let k = 0;
for (const b of BODIES)
  for (let i = 0; i < HALVES; i++) out[k++] = p.bodyPosition(start + i / 2, b, { type: 'tropical' }).longitude;
fs.writeFileSync(process.argv[2], Buffer.from(out.buffer));
