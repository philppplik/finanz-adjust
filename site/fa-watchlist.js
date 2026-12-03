/* FA watchlist: local slugs only. No requests, telemetry, account or dependency. */
(() => {
  'use strict';
  const key = 'fa-watchlist-v1';
  const max = 100;
  const slugPattern = /^[a-z0-9-]{1,100}$/;
  const toggles = [...document.querySelectorAll('[data-fa-watch-toggle]')];
  const list = document.querySelector('[data-fa-watch-list]');
  const empty = document.querySelector('[data-fa-watch-empty]');
  const first = document.querySelector('[data-fa-watch-first]');
  const count = document.querySelector('[data-fa-watch-count]');
  const status = document.querySelector('[data-fa-watch-status]');
  const warning = document.querySelector('[data-fa-watch-warning]');
  const catalogElement = document.querySelector('#fa-watch-catalog');
  let catalog = null;
  let persistent = true;
  let saved = [];

  function decode(raw) {
    try {
      const slugs = JSON.parse(raw || '[]');
      return Array.isArray(slugs)
        ? [...new Set(slugs.filter(slug => typeof slug === 'string' && slugPattern.test(slug)))].slice(0, max)
        : [];
    } catch { return []; }
  }

  function offline() {
    persistent = false;
    if (warning) warning.hidden = false;
  }

  function read() {
    if (!persistent) return;
    try { saved = decode(window.localStorage.getItem(key)); }
    catch { offline(); }
  }

  function persist() {
    if (!persistent) return;
    try {
      if (saved.length) window.localStorage.setItem(key, JSON.stringify(saved));
      else window.localStorage.removeItem(key);
    } catch { offline(); }
  }

  function node(tag, className, value) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (value) element.textContent = value;
    return element;
  }

  function render() {
    for (const toggle of toggles) {
      const selected = saved.includes(toggle.dataset.faWatchToggle);
      toggle.setAttribute('aria-pressed', String(selected));
      const label = toggle.querySelector('span');
      if (label) label.textContent = selected ? 'Gemerkt' : 'Merken';
      toggle.hidden = false;
    }
    if (!list || !catalog) return;
    const valid = saved.filter(slug => Object.hasOwn(catalog, slug) && Array.isArray(catalog[slug]));
    list.replaceChildren();
    for (const slug of valid) {
      const [name, ticker, exchange] = catalog[slug];
      const row = node('li', 'fa-watch-row');
      const detail = node('a', 'fa-watch-detail');
      detail.href = '/aktien/' + slug + '/';
      detail.append(node('strong', '', name), node('small', '', ticker + ' · ' + exchange));
      const remove = node('button', 'fa-watch-remove', 'Entfernen');
      remove.type = 'button';
      remove.dataset.faWatchRemove = slug;
      remove.setAttribute('aria-label', name + ' von der Watchlist entfernen');
      row.append(detail, remove);
      list.append(row);
    }
    list.hidden = !valid.length;
    empty.hidden = !!valid.length;
    count.hidden = !valid.length;
    count.textContent = valid.length + (valid.length === 1 ? ' Aktie' : ' Aktien');
  }

  function report(message) {
    if (status) status.textContent = message + (persistent ? '' : ' Nur vorübergehend auf dieser Seite.');
  }

  if (catalogElement) {
    try { catalog = JSON.parse(catalogElement.textContent); }
    catch { catalog = {}; }
  }
  read();
  render();

  for (const toggle of toggles) {
    toggle.addEventListener('click', () => {
      const slug = toggle.dataset.faWatchToggle;
      if (!slugPattern.test(slug)) return;
      const name = toggle.dataset.faWatchName;
      read();
      const selected = saved.includes(slug);
      if (!selected && saved.length >= max) {
        report('Die Watchlist ist voll. Entferne zuerst eine der 100 gespeicherten Aktien.');
        if (warning) {
          warning.hidden = false;
          warning.textContent = 'Deine Watchlist kann bis zu 100 Aktien speichern. Entferne zuerst einen Eintrag.';
        }
        return;
      }
      if (persistent && warning) {
        warning.hidden = true;
        warning.textContent = initialWarning;
      }
      saved = selected ? saved.filter(item => item !== slug) : [...saved, slug];
      persist();
      render();
      report(name + (selected ? ' entfernt.' : ' gemerkt.'));
    });
  }

  if (list) {
    list.addEventListener('click', event => {
      const remove = event.target.closest('[data-fa-watch-remove]');
      if (!remove || !list.contains(remove)) return;
      const buttons = [...list.querySelectorAll('button')];
      const index = buttons.indexOf(remove);
      const slug = remove.dataset.faWatchRemove;
      const name = catalog?.[slug]?.[0];
      if (!name) return;
      read();
      saved = saved.filter(item => item !== slug);
      persist();
      render();
      report(name + ' entfernt.');
      const remaining = list.querySelectorAll('button');
      const next = remaining[Math.min(index, remaining.length - 1)] || first;
      next?.focus();
    });
  }

  const initialWarning = warning?.textContent || '';
  window.addEventListener('storage', event => {
    if (!persistent || (event.key !== key && event.key !== null)) return;
    const active = document.activeElement;
    const controls = list ? [...list.querySelectorAll('button')] : [];
    const oldIndex = controls.indexOf(active);
    read();
    render();
    if (oldIndex >= 0) {
      const remaining = [...list.querySelectorAll('button')];
      const next = remaining.find(b => b.dataset.faWatchRemove === active.dataset.faWatchRemove)
        || remaining[Math.min(oldIndex, remaining.length - 1)] || first;
      next?.focus();
    }
  });
})();
