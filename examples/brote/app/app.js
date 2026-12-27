// Brote: a tiny fictional plant diary, used only to demo Claqueta.
// Open it with ?lang=es or ?lang=en. All data is made up; nothing is saved.
const TEXT = {
  es: {
    today: 'Hoy', plants: 'Mis plantas', new: 'Nueva planta', history: 'Últimos riegos', name: 'Nombre',
    kind: 'Tipo de planta', every: 'Regar cada', days: 'días', cancel: 'Cancelar', save: 'Guardar', water: 'Regar',
    tip: 'Toca la tierra antes de regar: si está húmeda, espera un día.',
    date: 'Jueves 14 de mayo', due: n => n === 1 ? 'planta para regar hoy' : 'plantas para regar hoy',
    each: n => `Cada ${n} días`, now: 'Ahora mismo', fern: 'Helecho', cactus: 'Cactus', monstera: 'Monstera', snake: 'Sansevieria',
    hint: 'Un cactus se riega poco: prueba con 15 días o más.',
    names: ['Helecho de la cocina', 'Monstera del salón', 'Cactus del balcón', 'Sansevieria del pasillo', 'Helecho del baño'],
    log: [['Helecho del baño', 'Ayer'], ['Helecho de la cocina', 'Hace 3 días'], ['Sansevieria del pasillo', 'Hace 4 días'], ['Monstera del salón', 'Hace 7 días']],
  },
  en: {
    today: 'Today', plants: 'My plants', new: 'New plant', history: 'Latest waterings', name: 'Name',
    kind: 'Kind of plant', every: 'Water every', days: 'days', cancel: 'Cancel', save: 'Save', water: 'Water',
    tip: 'Touch the soil before watering: if it is damp, wait a day.',
    date: 'Thursday, May 14', due: n => n === 1 ? 'plant to water today' : 'plants to water today',
    each: n => `Every ${n} days`, now: 'Just now', fern: 'Fern', cactus: 'Cactus', monstera: 'Monstera', snake: 'Snake plant',
    hint: 'A cactus needs little water: try 15 days or more.',
    names: ['Kitchen fern', 'Living room monstera', 'Balcony cactus', 'Hallway snake plant', 'Bathroom fern'],
    log: [['Bathroom fern', 'Yesterday'], ['Kitchen fern', '3 days ago'], ['Hallway snake plant', '4 days ago'], ['Living room monstera', '7 days ago']],
  },
};
const lang = new URLSearchParams(location.search).get('lang') === 'en' ? 'en' : 'es';
const t = TEXT[lang];
const $ = s => document.querySelector(s);
const make = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };

const LEAVES = {
  fern: '<g stroke="#2f8f56" stroke-width="3" fill="none" stroke-linecap="round"><path d="M32 46C30 30 24 20 12 16M32 46C33 28 32 18 32 8M32 46C35 30 41 20 53 16M32 46C27 36 19 32 8 32M32 46C37 36 46 32 56 32"/></g>',
  cactus: '<g fill="#3a9a62"><rect x="25" y="10" width="14" height="38" rx="7"/><path d="M25 34h-5a6 6 0 0 1-6-6v-6h6v5h5zM39 30h5v-8h6v9a5 5 0 0 1-5 5h-6z"/></g><circle cx="32" cy="10" r="4" fill="#e27a5f"/>',
  monstera: '<g fill="#1f7a45"><path d="M31 44C14 42 8 28 14 12c5 4 6 4 8 10l3-8c8 6 10 18 6 30Z"/><path d="M34 44c-2-12 2-22 12-28l1 8 7-5c3 14-6 24-20 25Z" fill="#3a9a62"/></g>',
  snake: '<g fill="#2f8f56"><path d="M28 48C20 34 22 20 18 10c10 8 14 22 14 38Z"/><path d="M33 48c-4-18 0-32 3-42 4 14 4 28 1 42Z" fill="#57b07a"/><path d="M37 48c0-14 4-24 11-31-1 12-3 22-7 31Z"/></g>',
};
function picture(kind) {
  const svg = `<svg class="plant" viewBox="0 0 64 64" aria-hidden="true">${LEAVES[kind]}<path d="M19 45h26l-3 14H22z" fill="#c8683f"/></svg>`;
  return make('template', { innerHTML: svg }).content.firstChild;
}

const kinds = ['fern', 'monstera', 'cactus', 'snake', 'fern'], every = [3, 7, 20, 14, 4];
const plants = t.names.map((name, i) => ({ name, kind: kinds[i], every: every[i], due: i < 3 }));
const log = [...t.log];
let view = 'today', kind = 'fern';

function draw() {
  $('#title').textContent = t[view];
  $('#date').textContent = t.date;
  for (const b of document.querySelectorAll('nav button')) b.toggleAttribute('aria-current', b.dataset.view === view);
  $('#today').hidden = view !== 'today';
  $('#plants').hidden = view !== 'plants';

  const due = plants.filter(p => p.due);
  $('#due-count').textContent = due.length;
  $('#due-text').textContent = t.due(due.length);
  $('#due').classList.toggle('done', !due.length);
  $('#due-list').replaceChildren(...due.map(p => make('li', {}, picture(p.kind),
    make('div', {}, make('b', { textContent: p.name }), make('small', { textContent: t.each(p.every) })),
    make('button', { className: 'water', textContent: t.water, onclick: () => { p.due = false; log.unshift([p.name, t.now]); draw(); } }))));
  $('#log').replaceChildren(...log.slice(0, 5).map(([name, when]) =>
    make('li', {}, make('b', { textContent: name }), make('small', { textContent: when }))));
  $('#grid').replaceChildren(...plants.map(p => make('article', {}, picture(p.kind),
    make('b', { textContent: p.name }), make('small', { textContent: t.each(p.every) }))));
}

function drawForm() {
  $('#kinds').replaceChildren(...Object.keys(LEAVES).map(k => {
    const b = make('button', { type: 'button', onclick: () => { kind = k; drawForm(); } }, picture(k), t[k]);
    b.dataset.kind = k; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', k === kind);
    return b;
  }));
  $('#hint').textContent = t.hint;
  $('#hint').hidden = !(kind === 'cactus' && +$('#days').value < 15);
}

document.documentElement.lang = lang;
document.querySelectorAll('[data-t]').forEach(e => { e.textContent = t[e.dataset.t]; });
document.querySelectorAll('nav button').forEach(b => { b.onclick = () => { view = b.dataset.view; draw(); }; });
$('#new-plant').onclick = () => { $('#form').reset(); kind = 'fern'; drawForm(); $('#dialog').showModal(); };
$('#cancel').onclick = () => $('#dialog').close();
$('#days').oninput = drawForm;
$('#form').onsubmit = () => {
  plants.unshift({ name: $('#name').value.trim(), kind, every: +$('#days').value, due: true });
  view = 'today'; draw();
};
draw();
