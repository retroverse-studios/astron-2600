// The ASTRON player: 6502.ts's embeddable emulator, Stellerator (MIT,
// Christian Speckner and contributors), with the console's switches as page
// buttons. The same as NUMERON's site/player-src.
// Built into ../player/player.js by `npm run build`.
//
//   AstronPlayer.mount({ canvas, rom: 'astron.bin', worker: 'player/worker.js',
//                          keys: element, onState: fn, phosphor: 0 to 1 })
//   -> { start(), reset(down), select(down), sound(on), resize(), stop() }
//
// The cartridge is a 3E: 64K of ROM and RAM of its own, set here rather than guessed.
import * as stelleratorModule from '6502.ts/lib/web/embedded/stellerator/Stellerator';

// The module is CommonJS and bundlers wrap its export in different ways.
function unwrap(m) {
  let v = m;
  while (v && typeof v !== 'function' && 'Stellerator' in v) v = v.Stellerator;
  while (v && typeof v !== 'function' && 'default' in v) v = v.default;
  return v;
}
const Stellerator = unwrap(stelleratorModule);

const VOLUME = 0.5;     // Stellerator's own default
const PHOSPHOR = 0.3;   // the picture does not flicker, so little is needed

function mount({ canvas, rom, worker, keys, onState, phosphor }) {
  const s = new Stellerator(canvas, worker, {
    keyboardTarget: keys || document,
    fullscreenViaKeyboard: false,
    pauseViaKeyboard: false,
    resetViaKeyboard: false,
    enableGamepad: true,
    enableTouch: true,
    pauseViaTouch: false,
    fullscreenViaTouch: false,
    tvEmulation: 'composite',
    scalingMode: 'qis',
    phosphorLevel: phosphor === undefined ? PHOSPHOR : phosphor,
    scanlineLevel: 0.15,
    volume: VOLUME,
  });
  const panel = () => s.getControlPanel();
  const say = (state) => onState && onState(state);
  let bytes = null;
  return {
    async start() {
      say('loading');
      if (!bytes) {
        const r = await fetch(rom, { cache: 'no-cache' });
        if (!r.ok) throw new Error(`Could not load ${rom}: ${r.status}`);
        bytes = new Uint8Array(await r.arrayBuffer());
      }
      const state = await s.run(bytes, 'ntsc', { cartridgeType: 'bankswitch_3E' });
      if (state === 'error') throw s.lastError() || new Error('The emulator could not start the game.');
      say('running');
      s.resize();
    },
    // The console's switches. RESET and SELECT are buttons: held while down.
    reset(down) { panel().reset().toggle(down); },
    select(down) { panel().select().toggle(down); },
    // Sound off sets the volume to nothing; the game plays on as before.
    sound(on) { s.setVolume(on ? VOLUME : 0); },
    resize() { s.resize(); },
    async stop() { await s.stop(); say('stopped'); },
  };
}

window.AstronPlayer = { mount };
