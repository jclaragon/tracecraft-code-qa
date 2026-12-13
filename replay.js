// Replay the same fictional input as examples/sales_replay/replay.py.
// The dashboard never reads a file or contacts an API.
(() => {
  const pages = [
    [['001', 'buyer@example.com'], ['002', 'buyer@example.com']],
    [['002', 'buyer@example.com'], ['003', 'another@example.org']]
  ];
  const modes = ['Imported', 'Unchanged', 'Updated'];
  const actions = [...document.querySelectorAll('#run button')];
  function simulate(stage) {
    const table = new Map();
    let states;
    for (let round = 0; round <= stage; round++) {
      const rows = new Map(pages.flat());
      if (round === 2) rows.set('001','updated@example.com');
      states = [];
      for (const [id,email] of rows) {
        const prior = table.get(id);
        states.push(!prior ? 0 : prior.email === email ? 1 : 2);
        table.set(id, {...prior,email});
      }
      if (!round) table.get('001').note = 'Keep me';
    }
    return {table, states};
  }
  function show(stage) {
    const {table, states} = simulate(stage);
    actions.forEach((a,i) => a.setAttribute('aria-pressed',String(i===stage)));
    const body = document.querySelector('#result tbody');
    body.replaceChildren();
    let i=0;
    for (const [id,record] of table) {
      const row=body.insertRow();
      row.insertCell().textContent=id;
      row.insertCell().textContent=record.email.split('@')[0];
      const status=row.insertCell(), outcome=states[i++];
      status.className='result'+outcome;
      status.textContent=modes[outcome];
    }
    const n=states.filter(v => !v).length, edited=states.filter(v => v===2).length;
    const hints=[
      'Sale 002 appears on both pages. One copy is enough.',
      'Sales 001 and 002 share a buyer. Both purchases stay.',
      'The buyer email on sale 001 changed. The manual note stayed.'
    ];
    document.querySelector('#summary').textContent=table.size+' rows · '+n+' new · '+edited+' updated';
    document.querySelector('#reason').textContent=hints[stage];
    document.querySelector('#note').textContent=table.get('001').note;
  }
  actions.forEach((el,i)=>el.addEventListener('click',()=>show(i)));
  show(0);
  document.querySelector('#run').hidden=false;
})();