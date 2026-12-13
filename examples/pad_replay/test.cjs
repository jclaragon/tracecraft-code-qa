'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {Replay, address, decode, registration, packet, rgbSize} = require('./pad.js');
function open() { const r = new Replay(); r.sync(0); return r; }
test('two rows of six, top left to bottom right', () => {
  assert.match(registration, /KEYS_TOTAL=12 KEYS_PER_ROW=6 BITMAPS=102/);
  assert.deepEqual(Array.from({length:12}, (_,k) => address(k)), ['0/0','0/1','0/2','0/3','0/4','0/5','1/0','1/1','1/2','1/3','1/4','1/5']);
  for (const n of [-1, 12, 1.3]) assert.throws(() => address(n));
});
test('all 4096 held sets from idle and back, with repeated reports', () => {
  for (let m=0;m<4096;m++) {
    const r=open(), input=new Uint8Array(64);
    input[0]=1; input[42]=(m<<1)|1; input[47]=(m>>7)|224;
    assert.equal(decode(input), m);
    const downs=r.push(decode(input));
    assert.deepEqual(r.push(m), []);
    const ups=r.push(0);
    assert.equal(downs.length,m.toString(2).split('1').length-1);
    assert.deepEqual(ups,downs.map(s=>s.replace('true','false')));
  }
});
test('key 7 to 8 crosses bytes on the bottom row', () => {
  const r=open();
  r.push(64);
  assert.deepEqual(r.push(128),['KEY-PRESS DEVICEID=bench12 KEY=1/0 PRESSED=false\n','KEY-PRESS DEVICEID=bench12 KEY=1/1 PRESSED=true\n']);
});
test('a held key cannot retrigger on reconnect, other buttons still work', () => {
  const r=open();
  assert.equal(r.push(3).length,2);
  r.drop(); assert.deepEqual(r.push(6),[]); r.sync(6);
  assert.deepEqual(r.push(7),['KEY-PRESS DEVICEID=bench12 KEY=0/0 PRESSED=true\n']);
  assert.deepEqual(r.push(1),[]);
  assert.equal(r.push(3).length,1);
  assert.equal(r.push(0).length,2);
});
test('invalid input does not change a pending release', () => {
  const r=open(); r.push(1);
  for (const x of [null,-1,4096,1.5]) assert.throws(()=>r.push(x));
  for (const x of [null, new Uint8Array(47),new Uint8Array(48)]) assert.throws(()=>decode(x));
  assert.throws(()=>r.sync(0));
  assert.equal(r.push(0).length,1);
});
test('RGB test pixels retain position, end in BGR order, padding stays zero', () => {
  const src=new Uint8Array(rgbSize);
  src.set([3,8,95]); src.set([18,20,7],rgbSize-3);
  const dst=packet(src);
  assert.equal(dst.length,31438);
  assert.deepEqual([...dst.slice(0,3)],[95,8,3]);
  assert.deepEqual([...dst.slice(rgbSize-3,rgbSize)],[7,20,18]);
  assert.equal(dst.slice(rgbSize).some(Boolean),false);
  assert.throws(()=>packet(src.slice(1)));
});
