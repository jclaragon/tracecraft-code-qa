// Node 24+. Run against the five unmodified sources in references.json.
'use strict';
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const assert=require('node:assert/strict'), vm=require('node:vm');
const {stripTypeScriptTypes}=require('node:module');
const {Replay, registration, decode, packet, rgbSize}=require('./pad.js');
const files=require('./references.json');
const source={};
for(const [name,ref] of Object.entries(files)){
  const bytes=fs.readFileSync(path.join(process.argv[2]||'local',name+'.txt'));
  assert.equal(crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),ref.blob,name);
  source[name]=bytes.toString('utf8').split('\n');
}
function part(file,a,b){return source[file].slice(a-1,b).join('\n')+'\n';}
// Only the pure parsing and numeric conversion functions. The numeric key
// fallback is unused because the sample always sends explicit row/column.
const subset=[
  part('codec',15,23),part('codec',39,42),part('codec',151,221),part('codec',276,282),
  'const surface = {gridSize:{columns:6,rows:2},',part('surface',419,434),'};',
  part('protocol',35,44),part('protocol',87,100),part('protocol',113,115),
  part('image',13,13),part('image',21,36),
  '({splitSatelliteCommand, parseLineParameters, isFalsey, surface, decodeKeyStates, encodeImage})'
].join('\n').replace(/^export /gm,'');
const upstream=vm.runInNewContext(stripTypeScriptTypes(subset),Object.create(null),{
  timeout:500,contextCodeGeneration:{strings:false,wasm:false}
});
const parse=(line,cmd)=>{
  const {command,body}=upstream.splitSatelliteCommand(line.trimEnd());
  assert.equal(command,cmd);
  return upstream.parseLineParameters(body);
};
const intro=parse(registration,'ADD-DEVICE');
assert.deepEqual([intro.KEYS_TOTAL,intro.KEYS_PER_ROW,intro.BITMAPS],['12','6','102']);
let edges=0;
for(let mask=0;mask<4096;mask++){
  const raw=new Uint8Array(64);
  raw[0]=1; raw[42]=(mask&127)*2; raw[47]=mask>>7;
  const bits=Array.from(upstream.decodeKeyStates(raw));
  const actual=decode(raw);
  assert.equal(actual,mask);
  const sim=new Replay();sim.sync(0);
  for(const pressed of [true,false]){
    const expected=bits.flatMap((on,i)=>on?[i]:[]);
    const seen=sim.push(pressed?actual:0).map(line=>{
      const p=parse(line,'KEY-PRESS');
      assert.equal(p.DEVICEID,intro.DEVICEID);
      assert.equal(!upstream.isFalsey(p.PRESSED),pressed);
      const [x,y]=upstream.surface.parseKeyParam(p.KEY);
      edges++;return y*6+x;
    });
    assert.deepEqual(seen,expected);
  }
}
assert.equal(edges,49152);
for(let key=0;key<12;key++){
  const rgb=Uint8Array.from({length:rgbSize},(_,i)=>(i*13+key*37+Math.floor(i/306))&255);
  const rgba=Uint8Array.from({length:102*102*4},(_,i)=>i%4===3?255:rgb[Math.floor(i/4)*3+i%4]);
  assert.deepEqual(packet(rgb),Uint8Array.from(upstream.encodeImage(rgba)));
}
console.log(JSON.stringify({sourceBlobs:5,emulatedReports:4096,parsedEdges:edges,rgbPatterns:12,
  bytesPerPattern:31438,usb:false,companionProcess:false,network:false},null,2));
