'use strict'
// Focused illustration for W1-1. The sample is a frozen pair of public reads,
// not a proof of transaction inclusion. There is no live RPC in the browser.
const BASE = '0x6a156bb17046cb941b79ac7691b242163f98a472'
const POSTED = '0x07de8ee6900cae3cc430b65d983b76e725019e9352ace666ad09cfbafe5c0c96'
const STATES = ['None', 'Open', 'Assigned', 'Submitted', 'Disputed', 'Accepted', 'Refunded', 'Resolved', 'Cancelled']
function decode(value, n) {
  if (typeof value !== 'string' || value.length !== 2 + 64 * n || !/^0x[0-9a-f]+$/i.test(value)) throw Error('Malformed word data')
  return value.slice(2).toLowerCase().match(/.{64}/g).map(x => '0x' + x)
}
function money(raw) {
  if (raw === null) return 'Unavailable'
  const n = BigInt(raw)
  if (n < 0n) throw Error('Expected an unsigned amount')
  const fraction = String(n % 1000000n).padStart(6, '0').replace(/0+$/, '').padEnd(2, '0')
  return String(n / 1000000n) + '.' + fraction
}
function describe(row, block) {
  if (!Number.isSafeInteger(row.id) || row.id <= 0 || !Number.isSafeInteger(block) || block < 1) throw Error('Invalid context')
  const t = decode(row.task, 11)
  const state = STATES[Number(BigInt(t[7]))]
  if (!state || state === 'None') throw Error('No known task')
  const item = {id:row.id, state, remaining:money(t[2]), posted:null, tx:null, note:'Receipt missing'}
  const r = row.receipt
  if (!r) return item
  try {
    const e = decode(r.data, 4)
    if (r.contract?.toLowerCase() !== BASE || !Number.isSafeInteger(r.block) || r.block < 1 || r.block > block ||
        !/^0x[a-f0-9]{64}$/i.test(r.tx) || !Array.isArray(r.topics) || r.topics.length !== 3 ||
        r.topics[0] !== POSTED || BigInt(decode(r.topics[1], 1)[0]) !== BigInt(row.id) ||
        decode(r.topics[2], 1)[0] !== t[0] || e[1] !== t[3] || e[2] !== t[8] || e[3] !== t[6]) {
      return {...item, note:'Receipt mismatch'}
    }
    return {...item, posted:money(e[0]), tx:r.tx, note:'Matched'}
  } catch {
    return {...item, note:'Invalid receipt'}
  }
}
if (typeof module !== 'undefined') module.exports = {describe, money, BASE}

