// The days the Sun changed sign, 1900 to 2099, from the ASTRON app's own
// engine (its Swiss Ephemeris). Writes tools/sun_days.txt: a line for each
// year, and the day of each month in Universal Time.
//   node tools/sun_days.mjs > tools/sun_days.txt
// Needs the app's repository, built, beside this one. Only the answers are kept here.
import * as core from '../../astrology/packages/core/dist/index.js';
import * as sweph from '../../astrology/packages/core/dist/ephemeris/sweph-provider.js';
const P = Object.values(sweph).find((v) => typeof v === 'function' && v.prototype?.bodyPosition);
const p = new P();
const lon = (jd) => p.bodyPosition(jd, 'sun', { type: 'tropical' }).longitude;
const jd = (y, m, d) => p.julianDayUt(new Date(Date.UTC(y, m - 1, d)));
if (process.argv[2]) {          // one moment's whole sky, for tools/mock.py: node tools/sun_days.mjs 1987-07-14T12:00Z
  const at = p.julianDayUt(new Date(process.argv[2]));
  for (const b of ['sun', 'moon', 'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto'])
    console.log(b, p.bodyPosition(at, b, { type: 'tropical' }).longitude.toFixed(2));
  process.exit();
}
for (let y = 1900; y < 2100; y++) {
  const row = [];
  for (let m = 1; m <= 12; m++) {
    let d = 17;                 // the first midnight after the change, less one, is the day it happened
    const sign = Math.floor(lon(jd(y, m, d)) / 30);
    while (Math.floor(lon(jd(y, m, d + 1)) / 30) === sign) d++;
    row.push(d);
  }
  console.log(y, row.join(' '));
}
