// The menu only selects a link. No form data, storage or network requests.
(() => {
  const tool = document.getElementById('quote-tool');
  const menu = document.getElementById('quote-languages');
  const panes = [...tool.querySelectorAll('.quote-pane')];
  const buttons = [...menu.querySelectorAll('button')];
  const selects = panes.map(p => p.querySelector('select'));
  function display(language, item) {
    panes.forEach((pane, i) => {
      selects[i].value = item;
      pane.querySelectorAll('.quote-offer').forEach(card => {
        card.hidden = card.dataset.service !== item;
      });
      pane.hidden = i !== language;
      buttons[i].setAttribute('aria-pressed', String(i === language));
    });
  }
  selects.forEach((el, i) => el.addEventListener('change', () => display(i, el.value)));
  buttons.forEach((el, i) => el.addEventListener('click', () => display(i, selects[i].value)));
  const lang = (navigator.language || '').toLowerCase().startsWith('es') ? 1 : 0;
  display(lang, selects[lang].value);
  document.getElementById('quote-fallback').hidden = true;
  menu.hidden = tool.hidden = false;
})();
