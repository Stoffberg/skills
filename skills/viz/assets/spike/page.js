
  const tip = document.getElementById('tip');
  const leaveHandlers = [];
  let tipOwner = null;
  function showTip(html, x, y, owner) {
    tip.innerHTML = html;
    tip.hidden = false;
    tipOwner = owner;
    const gap = 14;
    let left = x + gap;
    if (left + tip.offsetWidth > window.innerWidth - 8) left = x - gap - tip.offsetWidth;
    let top = y + gap;
    if (top + tip.offsetHeight > window.innerHeight - 8) top = y - gap - tip.offsetHeight;
    tip.style.transform = 'translate(' + Math.max(8, left) + 'px,' + Math.max(8, top) + 'px)';
  }
  function hideTip(owner) {
    if (owner && owner !== tipOwner) return;
    tip.hidden = true;
    tipOwner = null;
  }
  function closeAll() { hideTip(); for (const done of leaveHandlers) done(); }
  document.addEventListener('pointerdown', (event) => { if (!event.target.closest('[data-tip-target]')) closeAll(); });
  window.addEventListener('scroll', () => hideTip(), { passive: true });
  document.addEventListener('keydown', (event) => { if (event.key === 'Escape') closeAll(); });

  function bindTip(target, onEnter, onLeave) {
    target.dataset.tipTarget = '';
    target.tabIndex = 0;
    leaveHandlers.push(onLeave);
    const open = (event) => { onEnter(); showTip(target.dataset.tip, event.clientX, event.clientY, target); };
    target.addEventListener('pointerenter', open);
    target.addEventListener('pointermove', open);
    target.addEventListener('pointerdown', open);
    target.addEventListener('pointerleave', (event) => {
      if (event.pointerType !== 'mouse') return;
      hideTip(target);
      onLeave();
    });
    target.addEventListener('focus', () => {
      if (!target.matches(':focus-visible')) return;
      onEnter();
      const box = target.getBoundingClientRect();
      showTip(target.dataset.tip, box.left + Math.min(box.width, 40), box.bottom, target);
    });
    target.addEventListener('blur', () => { hideTip(target); onLeave(); });
  }

  for (const part of document.querySelectorAll('.flow .part')) {
    bindTip(part, () => part.classList.add('picked'), () => part.classList.remove('picked'));
  }

  for (const list of document.querySelectorAll('.rows')) {
    const items = [...list.querySelectorAll('.row')];
    for (const item of items) {
      bindTip(
        item,
        () => { list.classList.add('focusing'); for (const other of items) other.classList.toggle('picked', other === item); },
        () => list.classList.remove('focusing'),
      );
    }
  }

  for (const chip of document.querySelectorAll('.chip')) {
    bindTip(chip, () => {}, () => {});
  }

  for (const rows of document.querySelectorAll('.rows')) {
    const bars = [...rows.querySelectorAll('.bar[data-value]')];
    const largest = Math.max(...bars.map((bar) => Number(bar.dataset.value)));
    for (const bar of bars) {
      bar.style.width = (Number(bar.dataset.value) / largest) * 100 + '%';
    }
  }

  // Diagrams: tokens ride their wires, and timed parts light up inside their windows.
  function windowsOf(text) {
    if (!text) return [];
    return text.split(' ').map((span) => span.split('-').map(Number));
  }
  const diagrams = [...document.querySelectorAll('svg.flow')].map((svg) => ({
    svg,
    startedAt: 0,
    tokens: [...svg.querySelectorAll('.token')].map((element) => {
      const wire = svg.querySelector(element.dataset.wire);
      return {
        element,
        wire,
        length: wire.getTotalLength(),
        reverse: element.hasAttribute('data-reverse'),
        from: Number(element.dataset.from),
        to: Number(element.dataset.to),
        halfWidth: Number(element.getAttribute('width')) / 2,
        halfHeight: Number(element.getAttribute('height')) / 2,
      };
    }),
    timed: [...svg.querySelectorAll('[data-on]')].map((element) => ({
      element,
      windows: windowsOf(element.dataset.on),
    })),
  }));

  function loopOf(diagram) {
    return Number(diagram.svg.dataset.loop) || 1;
  }

  function draw(diagram, seconds) {
    for (const token of diagram.tokens) {
      const visible = seconds >= token.from && seconds < token.to;
      token.element.style.display = visible ? '' : 'none';
      if (!visible) continue;
      let progress = (seconds - token.from) / (token.to - token.from);
      if (token.reverse) progress = 1 - progress;
      const point = token.wire.getPointAtLength(progress * token.length);
      token.element.setAttribute('x', point.x - token.halfWidth);
      token.element.setAttribute('y', point.y - token.halfHeight);
    }
    for (const timed of diagram.timed) {
      const active = timed.windows.some(([from, to]) => seconds >= from && seconds < to);
      timed.element.classList.toggle('on', active);
    }
  }

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let paused = reducedMotion;
  let speed = 1;
  let elapsed = 3;
  let previousFrame = performance.now();

  function frame(now) {
    if (!paused) {
      elapsed += ((now - previousFrame) / 1000) * speed;
    }
    previousFrame = now;
    for (const diagram of diagrams) draw(diagram, (elapsed - diagram.startedAt) % loopOf(diagram));
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  const pauseButtons = [...document.querySelectorAll('[data-pause]')];
  function showPauseState() {
    for (const button of pauseButtons) button.textContent = paused ? 'Play ' : 'Pause';
  }
  for (const button of pauseButtons) {
    button.addEventListener('click', () => {
      paused = !paused;
      showPauseState();
    });
  }
  showPauseState();

  const speedButtons = [...document.querySelectorAll('[data-speed]')];
  for (const button of speedButtons) {
    button.addEventListener('click', () => {
      speed = Number(button.dataset.speed);
      for (const other of speedButtons) other.classList.toggle('active', other.dataset.speed === button.dataset.speed);
    });
  }

  // Navigation: mark the section being read.
  const tocLinks = [...document.querySelectorAll('.toc > a')];
  const tocTargets = tocLinks.map((link) => document.getElementById(link.getAttribute('href').slice(1)));
  function markSection() {
    let current = 0;
    tocTargets.forEach((target, index) => {
      if (target && target.getBoundingClientRect().top < window.innerHeight * 0.35) current = index;
    });
    tocLinks.forEach((link, index) => link.classList.toggle('active', index === current));
    const toc = tocLinks.length ? tocLinks[0].parentElement : null;
    if (toc && current > 0 && toc.scrollWidth > toc.clientWidth) toc.scrollLeft = tocLinks[current].offsetLeft - 16;
  }
  if (tocLinks.length) {
    window.addEventListener('scroll', markSection, { passive: true });
    markSection();
  }


  // Explorers: pick an item, its pane shows. Panes share one grid cell, so nothing moves.
  const explorers = [...document.querySelectorAll('[data-explorer]')].map((root) => {
    const items = [...root.querySelectorAll('[data-target]')];
    const panes = [...root.querySelectorAll('.ex-pane')];
    function select(id, reveal) {
      for (const item of items) {
        const on = item.dataset.target === id;
        item.classList.toggle('active', on);
        item.setAttribute('aria-selected', on ? 'true' : 'false');
        if (on && reveal) {
          const list = item.closest('.ex-list');
          if (list && list.scrollHeight > list.clientHeight) {
            list.scrollTop = item.offsetTop - list.clientHeight / 2 + item.offsetHeight / 2;
          }
        }
      }
      for (const pane of panes) pane.classList.toggle('active', pane.id === id);
    }
    function step(from, delta) {
      const visible = items.filter((item) => !item.classList.contains('off'));
      const index = visible.indexOf(from);
      const next = visible[Math.min(visible.length - 1, Math.max(0, index + delta))];
      if (next) { select(next.dataset.target, true); next.focus({ preventScroll: true }); }
    }
    for (const item of items) {
      item.addEventListener('click', () => select(item.dataset.target, false));
      item.addEventListener('keydown', (event) => {
        if (event.key === 'ArrowDown' || event.key === 'ArrowRight') { event.preventDefault(); step(item, 1); }
        if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') { event.preventDefault(); step(item, -1); }
        if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); select(item.dataset.target, false); }
      });
    }
    // Filters dim what does not match; they never remove a row.
    const filters = [...root.querySelectorAll('[data-filter]')];
    const chosen = {};
    function applyFilters() {
      for (const item of items) {
        const matches = Object.entries(chosen).every(([key, value]) => value === 'all' || item.dataset[key] === value);
        item.classList.toggle('off', !matches);
      }
      const active = items.find((item) => item.classList.contains('active'));
      if (active && active.classList.contains('off')) {
        const first = items.find((item) => !item.classList.contains('off'));
        if (first) select(first.dataset.target, true);
      }
    }
    for (const button of filters) {
      const key = button.dataset.filter;
      const value = button.dataset.value;
      const count = value === 'all' ? items.length : items.filter((item) => item.dataset[key] === value).length;
      button.textContent = button.textContent + ' · ' + count;
      button.addEventListener('click', () => {
        chosen[key] = value;
        for (const other of filters) if (other.dataset.filter === key) other.classList.toggle('active', other === button);
        applyFilters();
      });
    }
    return { root, select, has: (id) => panes.some((pane) => pane.id === id) };
  });

  // Evidence and questions: one at a time, picked from a menu or stepped through.
  for (const ev of document.querySelectorAll('[data-ev]')) {
    const panes = [...ev.querySelectorAll('.ex-pane')];
    const menu = ev.querySelector('select');
    const count = ev.querySelector('.dx-count');
    let index = 0;
    function showPiece(next) {
      index = (next + panes.length) % panes.length;
      panes.forEach((pane, position) => pane.classList.toggle('active', position === index));
      menu.value = panes[index].id;
      count.textContent = (index + 1) + ' of ' + panes.length;
    }
    menu.addEventListener('change', () => showPiece(panes.findIndex((pane) => pane.id === menu.value)));
    for (const button of ev.querySelectorAll('[data-ev-step]')) {
      button.addEventListener('click', () => showPiece(index + Number(button.dataset.evStep)));
    }
    ev.addEventListener('keydown', (event) => {
      if (event.target === menu) return;
      if (event.key === 'ArrowRight') { event.preventDefault(); showPiece(index + 1); }
      if (event.key === 'ArrowLeft') { event.preventDefault(); showPiece(index - 1); }
    });
    showPiece(0);
    explorers.push({ root: ev, select: (id) => showPiece(panes.findIndex((pane) => pane.id === id)), has: (id) => panes.some((pane) => pane.id === id) });
  }

  // A link to a pane, from anywhere on the page, selects it and brings its explorer into view.
  function openPane(id, scroll) {
    const explorer = explorers.find((candidate) => candidate.has(id));
    if (!explorer) return false;
    explorer.select(id, true);
    if (scroll) explorer.root.scrollIntoView({ block: 'start' });
    return true;
  }
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    const id = link.getAttribute('href').slice(1);
    if (openPane(id, true)) {
      event.preventDefault();
      history.replaceState(null, '', '#' + id);
    }
  });
  if (location.hash.length > 1) openPane(location.hash.slice(1), true);

  // Explore or read everything.
  const modeButtons = [...document.querySelectorAll('[data-mode]')];
  for (const button of modeButtons) {
    button.addEventListener('click', () => {
      document.documentElement.classList.toggle('read-all', button.dataset.mode === 'all');
      for (const other of modeButtons) other.classList.toggle('active', other === button);
    });
  }

  for (const cell of document.querySelectorAll('.evc, .scores td[data-tip]')) bindTip(cell, () => {}, () => {});
  {
    const picker = document.querySelector('[data-flows]');
    const take = document.querySelector('[data-flow-take]');
    const buttons = [...picker.querySelectorAll('button')];
    const svgs = [...document.querySelectorAll('.pick-flow')];
    for (const button of buttons) {
      button.addEventListener('click', () => {
        for (const other of buttons) other.classList.toggle('active', other === button);
        for (const svg of svgs) svg.classList.toggle('active', svg.dataset.flow === button.dataset.flow);
        take.textContent = button.dataset.take;
      });
    }
  }
