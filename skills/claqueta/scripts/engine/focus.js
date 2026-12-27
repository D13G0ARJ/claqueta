// Visible cursor, click ripples and colour frames, injected into every page
// before it paints. Everything hangs from <html>, not <body>: SPA navigation
// (Turbo, Livewire, htmx...) replaces the whole <body>.
(() => {
  if (window.__focus || window.top !== window) return;

  const CSS = `
  #cq-host{position:fixed;inset:0;width:auto;height:auto;margin:0;padding:0;border:0;overflow:visible;
    background:none;pointer-events:none;z-index:2147483647}
  #cq-cursor{position:fixed;left:0;top:0;width:34px;height:40px;pointer-events:none;
    z-index:2147483647;transform:translate(-200px,-200px);will-change:transform}
  #cq-cursor .halo{position:absolute;left:-17px;top:-17px;width:34px;height:34px;border-radius:50%;
    background:rgba(250,204,21,.28);box-shadow:0 0 0 2px rgba(250,204,21,.55)}
  #cq-cursor svg{position:absolute;left:0;top:0;filter:drop-shadow(0 3px 4px rgba(0,0,0,.45));
    transition:transform .12s ease-out;transform-origin:4px 4px}
  #cq-cursor.down svg{transform:scale(.82)}
  #cq-cursor.touch svg{display:none}
  #cq-cursor.touch .halo{left:-21px;top:-21px;width:42px;height:42px;background:rgba(250,204,21,.42);
    box-shadow:0 0 0 3px rgba(250,204,21,.95),0 4px 10px rgba(0,0,0,.3);transition:transform .12s}
  #cq-cursor.touch.down .halo{transform:scale(.8)}
  .cq-ripple{position:fixed;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;
    border:4px solid rgba(250,204,21,.95);background:rgba(250,204,21,.25);pointer-events:none;
    z-index:2147483646;animation:cqRipple .75s ease-out forwards}
  @keyframes cqRipple{from{transform:scale(.3);opacity:1}to{transform:scale(1.9);opacity:0}}
  /* Only opacity and transform are animated: animating shadows repaints the
     whole screen and makes the recording fall behind the voice. */
  .cq-frame{position:fixed;border-radius:14px;box-sizing:border-box;border:4px solid var(--c);
    animation:cqIn .3s cubic-bezier(.2,.8,.2,1) both}
  .cq-frame::before{content:'';position:absolute;inset:-10px;border-radius:19px;border:6px solid var(--c);
    opacity:.25;animation:cqPulse 1.8s ease-in-out infinite;will-change:opacity}
  .cq-dim{position:fixed;inset:0;background:rgba(15,23,42,.45);transition:opacity .25s}
  .cq-frame.out{animation:cqOut .25s ease-in forwards}
  @keyframes cqIn{from{opacity:0;transform:scale(1.06)}}
  @keyframes cqPulse{50%{opacity:.5}}
  @keyframes cqOut{to{opacity:0;transform:scale(.97)}}
  .cq-label{position:absolute;left:-4px;bottom:calc(100% + 8px);white-space:nowrap;
    background:var(--c);color:#fff;font:700 17px/1.2 system-ui,-apple-system,'Segoe UI',sans-serif;
    padding:7px 13px;border-radius:10px;box-shadow:0 6px 18px rgba(0,0,0,.28)}
  .cq-label.below{bottom:auto;top:calc(100% + 8px)}
  .cq-num{display:inline-grid;place-items:center;width:24px;height:24px;margin-right:8px;
    border-radius:50%;background:#fff;color:var(--c);font-weight:800;font-size:15px;vertical-align:-2px}`;

  let host, layer, cursor, covers = 0, last = {x: -200, y: -200}, nextId = 1;
  const frames = new Map();
  // Remember the pointer between pages so it never jumps on navigation.
  try { last = JSON.parse(sessionStorage.getItem('cq-pos')) || last; } catch (_) {}

  function mount() {
    const root = document.documentElement;
    if (!root) return;
    if (!document.getElementById('cq-style')) {
      const s = document.createElement('style');
      s.id = 'cq-style'; s.textContent = CSS; root.appendChild(s);
    }
    if (host && host.isConnected) return;
    host = document.createElement('div'); host.id = 'cq-host'; host.popover = 'manual';
    layer = document.createElement('div');
    for (const f of frames.values()) layer.append(...[f.dim, f.node].filter(Boolean));
    cursor = document.createElement('div'); cursor.id = 'cq-cursor';
    cursor.innerHTML = '<div class="halo"></div><svg width="34" height="40" viewBox="0 0 34 40">' +
      '<path d="M4 3 L4 33 L12 25.5 L17.5 37.5 L23 35 L17.6 23.2 L28.5 23.2 Z" ' +
      'fill="#111827" stroke="#fff" stroke-width="2.6" stroke-linejoin="round"/></svg>';
    if (window.__focusTouch) cursor.classList.add('touch');
    host.append(layer, cursor); root.appendChild(host);
    host.showPopover();
    place(last.x, last.y);
  }

  // A modal <dialog> or a popover lives in the browser's top layer, above any
  // z-index. We live there too, and climb back on top whenever one opens.
  function stayOnTop() {
    const now = document.querySelectorAll('dialog:modal,[popover]:popover-open').length;
    if (now > covers && host && host.isConnected) { host.hidePopover(); host.showPopover(); }
    covers = now;
  }

  function place(x, y) {
    last = {x, y};
    try { sessionStorage.setItem('cq-pos', JSON.stringify(last)); } catch (_) {}
    if (cursor) cursor.style.transform = `translate(${x}px, ${y}px)`;
  }

  addEventListener('mousemove', e => { mount(); place(e.clientX, e.clientY); }, true);
  addEventListener('pointerdown', e => {
    mount();
    cursor.classList.add('down');
    const r = document.createElement('div');
    r.className = 'cq-ripple'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
    host.appendChild(r); setTimeout(() => r.remove(), 800);
  }, true);
  addEventListener('pointerup', () => cursor && cursor.classList.remove('down'), true);

  // ------------------------------------------------------------ finding things
  const visible = e => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width >= 2 && r.height >= 2 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0';
  };
  const says = (e, t) => (e.innerText || e.value || '').includes(t);

  // By CSS, by the text people read, or both. With text alone, the SMALLEST
  // visible element wins, so a frame never surrounds the whole page.
  function find(q) {
    let scope = document;
    if (q.within) {
      scope = [...document.querySelectorAll(q.within.css)].filter(visible)
        .find(e => !q.within.text || says(e, q.within.text));
      if (!scope) return null;
    }
    let els = [...scope.querySelectorAll(q.css || '*')]
      .filter(e => !e.closest('#cq-host') && visible(e) && (!q.text || says(e, q.text)));
    if (!q.css) {
      const area = e => { const r = e.getBoundingClientRect(); return r.width * r.height; };
      els = els.map(e => [area(e), e]).sort((a, b) => a[0] - b[0]).map(p => p[1]);
    }
    let el = els[q.nth || 0] || null;
    for (let i = 0; el && i < (q.up || 0) && el.parentElement; i++) el = el.parentElement;
    return el;
  }

  function box(q, scroll) {
    const el = find(q);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    if (scroll && (r.top < 0 || r.bottom > innerHeight)) {
      // Too tall to fit: align its top, or its header would end up off screen.
      el.scrollIntoView({block: r.height > innerHeight * .75 ? 'start' : 'center', behavior: 'smooth'});
      return {scrolling: true};
    }
    return {x: r.x + r.width / 2, y: r.y + r.height / 2};
  }

  // -------------------------------------------------------------------- frames
  function follow() {
    stayOnTop();
    for (const f of frames.values()) {
      if (!f.el || !f.el.isConnected) f.el = find(f.q);   // the app repainted it
      f.node.style.display = f.el ? '' : 'none';
      if (!f.el) continue;
      const r = f.el.getBoundingClientRect(), p = f.pad;
      const at = [r.x, r.y, r.width, r.height].join();
      if (at === f.at) continue;
      f.at = at;
      if (f.dim) {        // everything dark except a hole over the element
        const [l, t, w, h] = [r.x - p, r.y - p, r.right + p, r.bottom + p].map(v => v + 'px');
        f.dim.style.clipPath = `polygon(evenodd,0 0,100% 0,100% 100%,0 100%,0 0,${l} ${t},${w} ${t},${w} ${h},${l} ${h},${l} ${t})`;
      }
      Object.assign(f.node.style, {left: r.x - p + 'px', top: r.y - p + 'px',
        width: r.width + 2 * p + 'px', height: r.height + 2 * p + 'px'});
      if (f.label) {
        f.label.classList.toggle('below', r.y - p < 56);
        const over = r.x - p - 4 + f.label.offsetWidth - (innerWidth - 12);
        f.label.style.left = (over > 0 ? -4 - over : -4) + 'px';
      }
    }
    requestAnimationFrame(follow);
  }
  requestAnimationFrame(follow);

  function mark(q, o) {
    mount();
    const el = find(q);
    if (!el) return 0;
    const node = document.createElement('div');
    node.className = 'cq-frame';
    node.style.setProperty('--c', o.color);
    let label = null;
    if (o.label) {
      label = document.createElement('div'); label.className = 'cq-label';
      if (o.number) {
        const n = document.createElement('span');
        n.className = 'cq-num'; n.textContent = o.number; label.appendChild(n);
      }
      label.appendChild(document.createTextNode(o.label)); node.appendChild(label);
    }
    let dim = null;
    if (o.dim) { dim = document.createElement('div'); dim.className = 'cq-dim'; layer.appendChild(dim); }
    layer.appendChild(node);
    frames.set(nextId, {q, el, node, label, dim, pad: o.pad});
    return nextId++;
  }

  function clear(id) {
    for (const i of id ? [id] : [...frames.keys()]) {
      const f = frames.get(i);
      if (!f) continue;
      frames.delete(i); f.node.classList.add('out');
      if (f.dim) f.dim.style.opacity = 0;
      setTimeout(() => { f.node.remove(); if (f.dim) f.dim.remove(); }, 300);
    }
  }

  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', mount); else mount();
  window.__focus = {box, mark, clear, position: () => last};
})();
