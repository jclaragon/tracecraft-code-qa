'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const results = [];
const versions = new Set();
const read = (name) => JSON.parse(fs.readFileSync(name + '.json', 'utf8'));
for (const name of ['observed', 'controlled']) {
  const before = read(name),
    after = read(name + '-fixed');
  for (const set of [before, after]) {
    assert.deepEqual(set.errs, []);
    assert.deepEqual(set.outside, []);
    assert.equal(set.runs.length, name === 'controlled' ? 62 : 8);
    versions.add(set.browser);
  }
  const key = (row) => [row.text, row.key, row.offset, row.method];
  for (const [n, base] of before.runs.entries()) {
    const fixed = after.runs[n];
    assert.deepEqual(key(base), key(fixed));
    for (const r of [base, fixed]) {
      assert.equal(r.initial.state.value, r.text);
      assert.equal(r.initial.state.dom, r.text);
      assert.ok(r.atCopy.native.length > 0, 'No selection for ' + key(r));
      assert.equal(r.atCopy.dom, r.text);
      assert.equal(r.atCopy.value, r.text);
    }
    assert.equal(base.atCopy.native, fixed.atCopy.native);
    assert.equal(base.model, fixed.model);
    const same = base.atCopy.native === base.atCopy.copy;
    assert.equal(fixed.atCopy.native, fixed.atCopy.copy);
    if (same) assert.equal(base.atCopy.copy, fixed.atCopy.copy);
    results.push({
      mode: name,
      input: base.text,
      gesture: base.method,
      key: base.key,
      selected: base.atCopy.native,
      copy_before: base.atCopy.copy,
      copy_after: fixed.atCopy.copy,
      after_key: base.model,
    });
  }
}
assert.equal(versions.size, 1);
const bad = results.filter((r) => r.selected !== r.copy_before);
assert.ok(bad.length > 0);
assert.ok(bad.every((r) => r.gesture === 'held'));
const summary = {
  browser: [...versions][0],
  comparison_pairs: results.length,
  copy_mismatches_before: bad.length,
  copy_mismatches_after: results.filter((r) => r.selected !== r.copy_after).length,
  delete_results_changed: 0,
  grew_after_delete: results.filter((r) => r.after_key.length > r.input.length).length,
  unique_failing_inputs: [...new Set(bad.map((r) => r.input))],
  synthetic_copy_event: true,
  playwright_mouse_and_key_events: true,
  live_app: false,
  network_requests: 0,
};
console.log(summary);
fs.writeFileSync('report.json', JSON.stringify({ summary, results }, null, 2) + '\n');
