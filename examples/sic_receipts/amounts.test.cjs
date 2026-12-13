'use strict'
const test = require('node:test')
const assert = require('node:assert/strict')
const {describe,money,BASE} = require('./amounts.js')
const data = require('./sample.json')
const row = data.records[1]
const get = r => describe(r, data.block)
test('public snapshot has four accepted tasks, with original amounts intact',()=>{
  assert.equal(data.chain,8453)
  assert.equal(data.contract,BASE)
  assert.deepEqual(data.records.map(get).map(t=>[t.id,t.state,t.posted,t.remaining,t.note]),[1,2,3,4].map(i=>[i,'Accepted',i===1?'1.00':'5.00','0.00','Matched']))
})
test('six-decimal integer amounts preserve exact precision',()=>{
  assert.equal(money('1'),'0.000001')
  assert.equal(money('1000050'),'1.00005')
  assert.equal(money('123456789012345678900012'),'123456789012345678.900012')
  assert.equal(money(null),'Unavailable')
  assert.throws(()=>money(-1))
})
test('missing receipt cannot turn into a zero award',()=>{
  const t=get({...row,receipt:null})
  assert.deepEqual([t.posted,t.remaining,t.state,t.tx],[null,'0.00','Accepted',null])
})
const cases={
 contract:r=>{r.contract='0x0'},
 transaction:r=>{r.tx='wrong'},
 future:r=>{r.block=data.block+1},
 topic:r=>{r.topics[0]=r.topics[1]},
 id:r=>{r.topics[1]=data.records[0].receipt.topics[1]},
 poster:r=>{r.topics[2]=r.topics[1]},
 payload:r=>{r.data=r.data.slice(0,-2)},
 deadline:r=>{r.data=r.data.slice(0,66)+'0'.repeat(64)+r.data.slice(130)},
 specification:r=>{r.data=r.data.slice(0,130)+'0'.repeat(64)+r.data.slice(194)},
 fee:r=>{r.data=r.data.slice(0,194)+'0'.repeat(64)}
}
for(const [name,alter] of Object.entries(cases)) test('rejects wrong '+name+' but keeps the known current amount',()=>{
  const copy=structuredClone(row)
  alter(copy.receipt)
  const t=get(copy)
  assert.deepEqual([t.posted,t.remaining,t.tx],[null,'0.00',null])
})
test('invalid current data raises a visible error',()=>{
  assert.throws(()=>get({...row,task:'0x'}))
  assert.throws(()=>get({...row,task:'0x'+'f'.repeat(704)}))
})

