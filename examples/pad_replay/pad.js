// Original, offline model. Inputs and outputs are values in memory.
'use strict';
const Pad = (() => {
  const width = 102, count = 12, cols = 6, rgbSize = width * width * 3;
  const registration = 'ADD-DEVICE DEVICEID=bench12 PRODUCT_NAME="DisplayPad rehearsal" KEYS_TOTAL=12 KEYS_PER_ROW=6 BITMAPS=102 BRIGHTNESS=false\n';

  function address(index) {
    if (!Number.isInteger(index) || index < 0 || index >= count) throw RangeError('key index');
    return Math.floor(index / cols) + '/' + (index % cols);
  }
  function decode(report) {
    if (!(report instanceof Uint8Array) || report.length < 48 || report[0] !== 1) throw RangeError('full key-state report required');
    return (report[42] >>> 1) | ((report[47] & 31) << 7);
  }
  function packet(rgb) {
    if (!(rgb instanceof Uint8Array) || rgb.length !== rgbSize) throw RangeError('expected 102 × 102 raw RGB');
    const pixels = new Uint8Array(31438);
    for (let i = 0; i < rgbSize; i += 3) {
      pixels[i] = rgb[i + 2]; pixels[i + 1] = rgb[i + 1]; pixels[i + 2] = rgb[i];
    }
    return pixels;
  }
  class Replay {
    #held = 0;
    #ready = false;
    #skip = 0;
    get ready() { return this.#ready; }
    drop() {
      this.#ready = false;
      this.#held = this.#skip = 0;
    }
    // After registration, first read the actual pad. Re-arm a held key only on release.
    sync(mask) {
      if (this.ready) throw Error('already synced');
      checkMask(mask);
      this.#skip = this.#held = mask;
      this.#ready = true;
    }
    push(mask) {
      checkMask(mask);
      if (!this.ready) return [];
      const changed = (mask ^ this.#held) & ~this.#skip;
      this.#held = mask;
      this.#skip &= mask;
      const messages = [];
      for (let i = 0; i < count; i++) {
        if (changed & (1 << i)) {
          const pressed = Boolean(mask & (1 << i));
          messages.push('KEY-PRESS DEVICEID=bench12 KEY=' + address(i) + ' PRESSED=' + pressed + '\n');
        }
      }
      return messages;
    }
  }
  function checkMask(mask) {
    if (!Number.isInteger(mask) || mask < 0 || mask >= (1 << count)) throw RangeError('12 keys only');
  }
  return { Replay, address, decode, registration, packet, rgbSize };
})();
if (typeof module !== 'undefined') module.exports = Pad;
