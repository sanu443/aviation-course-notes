'use strict';
/* ---- Cursuri: the course reader. Uses el, svg, api, randeaza, vedere, intreaba, norm… from app.js ---- */
let biblioteca = null, cititor = null;      // [{id, nume, capitole}], saved state
let pagina = null;                          // {adresa, curs, i, lista} of the open page
let incarca = 0;                            // only the last requested page is shown
let asezata = false;                        // the open page is complete and at its place: scrolling counts as reading
const CULORI = {galben: 'Galben', verde: 'Verde', albastru: 'Albastru', roz: 'Roz'};
const cursDe = adresa => biblioteca.find(c => c.id === adresa.split('/')[0]);
const paginiDe = c => c.capitole.flatMap(k => k.pagini.map(p => ({...p, capitol: k})));
const stareCurs = id => cititor.cursuri[id] ||= {pagina: null, pozitie: 0, citite: []};
const salveaza = date => api('curs_stare', date).catch(() => {});

async function incarcaCursuri() {
  if (biblioteca) return true;
  $('c-grila').replaceChildren(el('div', 'q-gol', 'Se încarcă…'));
  try { const r = await api('cursuri'); biblioteca = r.cursuri; cititor = r.stare; } catch (e) { $('c-grila').replaceChildren(el('div', 'q-gol', e.message)); return false; }
  marimeText();
  return true;
}
$('b-cursuri').onclick = async () => {
  $('panou').hidden = true; vedere('cursuri');
  if (!await incarcaCursuri()) return;
  if (pagina) return lasaPozitia(stareCurs(pagina.curs.id).pozitie);        // still open: as it was left
  const c = cititor.ultim && cititor.cursuri[cititor.ultim];
  c && c.pagina ? citeste(c.pagina) : raft();
};

/* ---- shelf ---- */
function raft() {
  retinePozitia();
  pagina = null; asezata = false; incarca++; ascundePop();
  $('c-raft').hidden = false; $('c-cititor').hidden = true;
  $('c-cauta-tot').value = ''; $('c-gasite-tot').replaceChildren(); $('c-grila').hidden = false;
  $('c-grila').replaceChildren(...biblioteca.map(c => {
    const s = stareCurs(c.id), p = paginiDe(c), n = p.filter(x => s.citite.includes(x.adresa)).length;
    const b = el('button', 'c-carte'), unde = p.find(x => x.adresa === s.pagina);
    b.append(el('strong', '', c.nume), el('small', '', unde ? `Ați rămas la: ${unde.titlu}` : 'Neînceput'), bara2(n / p.length), el('small', '', `${n} din ${p.length} pagini citite`));
    b.dataset.curs = c.id;
    b.onclick = () => citeste(s.pagina || (p.find(x => !x.capitol.intro) || p[0]).adresa);
    return b;
  }));
}
function bara2(f) { const b = el('span', 'c-bara'), i = el('i'); i.style.width = Math.round(f * 100) + '%'; b.append(i); return b; }
$('c-inapoi').onclick = raft;

/* ---- one page ---- */
// tinta: {cauta: 'words'} or {insemnare: id}; without it the saved place is restored.
async function citeste(adresa, tinta) {
  vedere('cursuri');
  if (!await incarcaCursuri()) return;
  const c = cursDe(adresa), lista = c && paginiDe(c), i = c ? lista.findIndex(p => p.adresa === adresa) : -1;
  if (i < 0) return raft();
  const acelasi = pagina && pagina.adresa === adresa;
  retinePozitia();
  if (!acelasi) {
    const eu = ++incarca;
    let p;
    try { p = await api('pagina', {adresa}); } catch (e) { p = {text: e.message}; }
    if (eu !== incarca) return;
    const cursNou = !pagina || pagina.curs !== c;
    pagina = {adresa, curs: c, i, lista}; asezata = false;
    $('c-raft').hidden = true; $('c-cititor').hidden = false;
    $('c-curs').replaceChildren(...biblioteca.map(x => new Option(x.nume, x.id, false, x === c)));
    randeaza(p.text || 'Pagina nu a fost găsită.', $('c-text'));
    for (const img of $('c-text').querySelectorAll('img')) img.loading = 'eager';
    $('c-unde').textContent = lista[i].capitol.titlu;
    for (const [b, d] of [['c-inainte-pag', -1], ['c-dupa-pag', 1]]) {
      const v = lista[i + d];
      $(b).style.visibility = v ? 'visible' : 'hidden';
      $(b).lastElementChild.textContent = v ? v.titlu : '';
      $(b).onclick = () => { if (d > 0) citita(adresa, true); citeste(v.adresa, {sus: true}); };
    }
    if (cursNou) { $('c-cauta').value = ''; $('c-gasite').replaceChildren(); }
    puneInsemnari(); deseneazaCuprins(); deseneazaInsemnari(); stareButoane(); ascundePop();
    await poze_gata();
    if (eu !== incarca) return;
  }
  CSS.highlights && CSS.highlights.delete('gasit');
  const s = stareCurs(c.id);
  if (tinta && tinta.cauta) arataGasit(tinta.cauta);
  else if (tinta && tinta.insemnare) {
    const m = $('c-text').querySelector(`[data-insemnare="${tinta.insemnare}"]`);
    if (m) { m.scrollIntoView({block: 'center'}); m.classList.add('aprins'); setTimeout(() => m.classList.remove('aprins'), 1500); }
  } else if (!acelasi) tinta && tinta.sus || s.pagina !== adresa ? $('c-foaie').scrollTop = 0 : lasaPozitia(s.pozitie);
  if (s.pagina !== adresa) s.pozitie = 0;
  s.pagina = adresa; cititor.ultim = c.id; s.pozitie = pozitie(); asezata = true;
  if (!acelasi) salveaza({pagina: adresa, pozitie: s.pozitie});
  progres();
}
// Pictures change the height of the page: wait for them (they are local) before going to a place in it.
function poze_gata() {
  const p = [...$('c-text').querySelectorAll('img')].filter(i => !i.complete).map(i => new Promise(r => { i.addEventListener('load', r); i.addEventListener('error', r); }));
  return Promise.race([Promise.all(p), asteapta(2500)]);
}
// The place in a page = number of the block at the top + the part of it already scrolled: does not depend on window or text size.
function pozitie() {
  if (!$('c-text').offsetParent) return stareCurs(pagina.curs.id).pozitie;        // hidden: keeps the last one
  const sus = $('c-foaie').getBoundingClientRect().top, b = [...$('c-text').children];
  for (let i = 0; i < b.length; i++) {
    const r = b[i].getBoundingClientRect();
    if (r.bottom > sus + 1) return i + Math.min(.999, Math.max(0, (sus - r.top) / (r.height || 1)));
  }
  return Math.max(0, b.length - 1);
}
function lasaPozitia(v) {
  const b = $('c-text').children[Math.floor(v)], f = $('c-foaie');
  if (!v || !b) { f.scrollTop = 0; return; }
  const r = b.getBoundingClientRect();
  f.scrollTop += r.top - f.getBoundingClientRect().top + r.height * (v % 1);
}
let ceasPozitie = 0;
function retinePozitia() {          // now, not after the pause
  if (!ceasPozitie || !pagina) return;
  clearTimeout(ceasPozitie); ceasPozitie = 0;
  salveaza({pagina: pagina.adresa, pozitie: stareCurs(pagina.curs.id).pozitie});
}
$('c-foaie').onscroll = () => {
  if (!asezata || !$('c-text').offsetParent) return;
  progres(); ascundePop();
  stareCurs(pagina.curs.id).pozitie = pozitie();
  clearTimeout(ceasPozitie); ceasPozitie = setTimeout(retinePozitia, 500);
};
addEventListener('pagehide', () => {
  if (pagina && ceasPozitie) fetch('/api/curs_stare', {method: 'POST', keepalive: true, headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({pagina: pagina.adresa, pozitie: stareCurs(pagina.curs.id).pozitie})});
});
function progres() {
  const f = $('c-foaie'), max = f.scrollHeight - f.clientHeight;
  $('c-progres').style.width = (max > 4 ? Math.min(100, f.scrollTop / max * 100) : 100) + '%';
  if (asezata && max > 4 && max - f.scrollTop < 40) citita(pagina.adresa, true);       // reached the end
}
function citita(adresa, da) {
  const l = stareCurs(adresa.split('/')[0]).citite, are = l.includes(adresa);
  if (are === da) return;
  da ? l.push(adresa) : l.splice(l.indexOf(adresa), 1);
  salveaza({citita: {adresa, da}});
  deseneazaCuprins(); stareButoane();
}
function stareButoane() {
  const c = stareCurs(pagina.curs.id).citite.includes(pagina.adresa), s = cititor.semne.includes(pagina.adresa);
  $('c-citita').textContent = c ? '✓ Pagină citită' : 'Marchează ca citită'; $('c-citita').setAttribute('aria-pressed', c);
  $('c-semn').setAttribute('aria-pressed', s); $('c-semn').title = $('c-semn').ariaLabel = s ? 'Scoate semnul de carte' : 'Pune semn de carte';
}
$('c-citita').onclick = () => citita(pagina.adresa, !stareCurs(pagina.curs.id).citite.includes(pagina.adresa));
$('c-semn').onclick = () => {
  const l = cititor.semne, a = pagina.adresa, da = !l.includes(a);
  da ? l.push(a) : l.splice(l.indexOf(a), 1);
  salveaza({semn: {adresa: a, da}}); stareButoane(); deseneazaInsemnari(); deseneazaCuprins();
};
$('c-curs').onchange = e => { const c = biblioteca.find(x => x.id === e.target.value); citeste(stareCurs(c.id).pagina || (paginiDe(c).find(p => !p.capitol.intro) || paginiDe(c)[0]).adresa); };
function marimeText() { $('c-text').style.fontSize = cititor.marime + 'px'; }
function marime(d) {
  const p = pozitie();
  cititor.marime = Math.min(24, Math.max(13, cititor.marime + d));
  marimeText(); lasaPozitia(p); salveaza({marime: cititor.marime});
}
$('c-mic').onclick = () => marime(-1);
$('c-mare').onclick = () => marime(1);
$('c-panou').onclick = () => lateral($('c-lateral').hidden);
function lateral(v) { $('c-lateral').hidden = !v; $('c-panou').setAttribute('aria-pressed', v); }
const ingust = () => innerWidth <= 860;                 // the panel covers the text (style.css)
if (ingust()) lateral(false);
function fila(v) {
  for (const b of $('c-file').children) b.setAttribute('aria-selected', b.dataset.fila === v);
  for (const x of ['cuprins', 'cautare', 'insemnari']) $('c-' + x).hidden = x !== v;
}
for (const b of $('c-file').children) b.onclick = () => fila(b.dataset.fila);
function mergi(adresa, tinta) { if (ingust()) lateral(false); citeste(adresa, tinta); }

/* ---- contents ---- */
function deseneazaCuprins() {
  const s = stareCurs(pagina.curs.id), copii = [], n = pagina.lista.filter(p => s.citite.includes(p.adresa)).length;
  const deschise = new Set([...$('c-cuprins').querySelectorAll('details[open]:not(.aici)')].map(d => d.dataset.cap));
  copii.push(bara2(n / pagina.lista.length), el('small', 'c-cate', `${n} din ${pagina.lista.length} pagini citite`));
  let parte = 0;
  pagina.curs.capitole.forEach((k, nr) => {
    if (k.parte && k.parte !== parte && !k.intro) copii.push(el('h4', '', 'Partea ' + (parte = k.parte)));
    const d = el('details'), h = el('summary', '', k.titlu), aici = k === pagina.lista[pagina.i].capitol;
    d.classList.toggle('aici', aici);
    d.dataset.cap = pagina.curs.id + nr; d.open = aici || deschise.has(d.dataset.cap);
    if (k.pagini.every(p => s.citite.includes(p.adresa))) h.classList.add('citit');
    d.append(h, ...k.pagini.map(p => {
      const b = el('button', p.adresa === pagina.adresa ? 'activ' : '', p.titlu);
      if (s.citite.includes(p.adresa)) b.classList.add('citit');
      if (cititor.semne.includes(p.adresa)) b.classList.add('semn');
      b.dataset.adresa = p.adresa;
      b.onclick = () => mergi(p.adresa, p.adresa === pagina.adresa ? undefined : {sus: true});
      return b;
    }));
    if (aici) {
      const t = [...$('c-text').querySelectorAll('h1, h2, h3, h4, h5, h6')].slice(1), b = d.querySelector('.activ');
      if (t.length) {
        const g = el('div', 'c-titluri');
        g.append(...t.map(x => { const y = el('button', '', x.textContent); y.onclick = () => { if (ingust()) lateral(false); x.scrollIntoView(); }; return y; }));
        b.after(g);
      }
    }
    copii.push(d);
  });
  const sus = $('c-cuprins').scrollTop;
  $('c-cuprins').replaceChildren(...copii);
  $('c-cuprins').scrollTop = sus;
  const a = $('c-cuprins').querySelector('.activ'), r = a.getBoundingClientRect(), q = $('c-cuprins').getBoundingClientRect();
  if (r.top < q.top || r.bottom > q.bottom) a.scrollIntoView({block: 'center'});
}

/* ---- search ---- */
function rezultate(cutie, g, text, cuCurs) {
  cutie.replaceChildren(...g.length ? g.map(x => {
    const b = el('button', 'c-gasit');
    if (cuCurs) b.append(el('small', '', cursDe(x.adresa).nume));
    b.append(el('strong', '', x.titlu), el('span', '', x.fragment));
    b.onclick = () => mergi(x.adresa, {cauta: text});
    return b;
  }) : [el('div', 'q-gol', 'Nimic găsit.')]);
}
function cautare(camp, cutie, tot) {
  let ceas = 0, nr = 0;
  $(camp).oninput = () => {
    clearTimeout(ceas);
    const text = $(camp).value.trim(), eu = ++nr;
    if (tot) $('c-grila').hidden = text.length > 1;
    if (text.length < 2) return $(cutie).replaceChildren();
    ceas = setTimeout(async () => {
      let g = [];
      try { g = await api('curs_cauta', {text, curs: tot ? null : pagina.curs.id}); } catch {}
      if (eu === nr) rezultate($(cutie), g, text, tot);
    }, 220);
  };
}
cautare('c-cauta', 'c-gasite', false);
cautare('c-cauta-tot', 'c-gasite-tot', true);
function arataGasit(text) {
  const u = unitati(), cauta = norm2(text).split(/\s+/).filter(Boolean), zone = [];
  for (const w of new Set([norm2(text).replace(/\s+/g, ' '), ...cauta]))
    for (const x of u) if (!x.formula) {
      const t = norm2(x.nod.nodeValue);
      for (let i = t.indexOf(w); i >= 0; i = t.indexOf(w, i + w.length)) { const r = new Range(); r.setStart(x.nod, i); r.setEnd(x.nod, i + w.length); zone.push(r); }
    }
  if (!zone.length) return $('c-foaie').scrollTop = 0;
  if (CSS.highlights) CSS.highlights.set('gasit', new Highlight(...zone));
  const f = $('c-foaie');
  f.scrollTop += zone[0].getBoundingClientRect().top - f.getBoundingClientRect().top - f.clientHeight / 3;
}
const norm2 = t => [...t].map(c => c.normalize('NFD')[0].toLowerCase()[0]).join('');     // same length as t

/* ---- highlights ---- */
// The shown text as a row of units: text nodes, and whole formulas counted as one character. Positions are counted along it.
function unitati() {
  const w = document.createTreeWalker($('c-text'), NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, n =>
    n.parentElement.closest('.katex') ? NodeFilter.FILTER_REJECT : n.nodeType === 3 || n.classList.contains('katex') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP);
  const out = []; let poz = 0;
  while (w.nextNode()) {
    const n = w.currentNode, formula = n.nodeType === 1, lung = formula ? 1 : n.nodeValue.length;
    if (lung) out.push({nod: n, formula, de: poz, la: poz += lung});
  }
  return out;
}
const textUnitati = (u, a, b) => u.filter(x => x.la > a && x.de < b)
  .map(x => x.formula ? (x.nod.querySelector('annotation') || x.nod).textContent : x.nod.nodeValue.slice(Math.max(0, a - x.de), b - x.de)).join('').replace(/\s+/g, ' ').trim();
function dinSelectie() {
  const s = getSelection();
  if (!s.rangeCount || s.isCollapsed) return null;
  const r = s.getRangeAt(0), u = unitati();
  if (!$('c-text').contains(r.startContainer) && !$('c-text').contains(r.endContainer)) return null;
  let a = -1, b = -1;
  for (const x of u) {
    if (!r.intersectsNode(x.nod)) continue;
    const de = x.nod === r.startContainer ? r.startOffset : 0, la = x.nod === r.endContainer ? r.endOffset : x.la - x.de;
    if (la <= de) continue;
    if (a < 0) a = x.de + de;
    b = x.de + la;
  }
  if (a < 0) return null;
  const text = textUnitati(u, a, b);
  return text ? {adresa: pagina.adresa, inceput: a, sfarsit: b, text, dreptunghi: r.getBoundingClientRect()} : null;
}
function puneInsemnari() {
  const t = $('c-text');
  for (const m of t.querySelectorAll('mark[data-insemnare]')) m.replaceWith(...m.childNodes);
  for (const f of t.querySelectorAll('.katex[data-insemnare]')) { f.classList.remove('insemnat', 'cu-nota', ...Object.keys(CULORI)); delete f.dataset.insemnare; }
  t.normalize();
  for (const x of cititor.insemnari.filter(x => x.adresa === pagina.adresa).sort((a, b) => a.data - b.data)) {
    let u = unitati(), {inceput: a, sfarsit: b} = x;
    if (textUnitati(u, a, b).slice(0, 20000) !== x.text) {              // the course text changed since: find the same words
      const tot = u.map(y => y.formula ? '￼' : y.nod.nodeValue).join(''), i = tot.indexOf(x.text);
      if (i < 0) { x.pierduta = true; continue; }
      a = i; b = i + x.text.length;
    }
    x.pierduta = false;
    for (const y of u) {
      const de = Math.max(a, y.de) - y.de, la = Math.min(b, y.la) - y.de;
      if (la <= de) continue;
      let m;
      if (y.formula) { m = y.nod; m.classList.add('insemnat'); }
      else {
        if (!y.nod.nodeValue.slice(de, la).trim() && /^(ARTICLE|BLOCKQUOTE|LI|UL|OL|TABLE|THEAD|TBODY|TR|DIV)$/.test(y.nod.parentElement.tagName)) continue;
        const r = new Range(); r.setStart(y.nod, de); r.setEnd(y.nod, la);
        m = el('mark', 'insemnat'); r.surroundContents(m);
      }
      m.classList.remove(...Object.keys(CULORI)); m.classList.add(x.culoare); m.classList.toggle('cu-nota', !!x.nota);
      m.dataset.insemnare = x.id; m.title = x.nota;
    }
  }
}
async function puneInsemnare(x) {
  let m;
  try { m = await api('insemnare', x); } catch (e) { intreaba('Însemnarea nu a putut fi salvată: ' + e.message); return null; }
  if (!m.id) return null;
  cititor.insemnari = cititor.insemnari.filter(y => y.id !== m.id).concat(m);
  if (pagina && m.adresa === pagina.adresa) puneInsemnari();
  deseneazaInsemnari();
  return m;
}
async function stergeInsemnare(id) {
  try { await api('insemnare_stergere', {id}); } catch { return; }
  cititor.insemnari = cititor.insemnari.filter(y => y.id !== id);
  puneInsemnari(); deseneazaInsemnari();
}
async function noteaza(x) {
  const d = $('c-nota');
  d.querySelector('blockquote').textContent = x.text.length > 220 ? x.text.slice(0, 220) + '…' : x.text;
  d.querySelector('textarea').value = x.nota || '';
  d.returnValue = ''; d.showModal();
  await new Promise(r => d.addEventListener('close', r, {once: true}));
  if (d.returnValue === 'da') await puneInsemnare({...x, nota: d.querySelector('textarea').value.trim()});
}
$('c-nota').querySelector('textarea').onkeydown = e => { if (e.key === 'Enter' && e.ctrlKey) { e.preventDefault(); $('c-nota').close('da'); } };

// The small toolbar: over a selection (x has no id) or over an existing highlight.
function pop(x, r) {
  const p = $('c-pop'), copii = [];
  const buton = (text, f) => { const b = el('button', '', text); b.onclick = () => { ascundePop(); f(); }; copii.push(b); };
  for (const c in CULORI) {
    const b = el('button', 'c-culoare ' + c); b.title = b.ariaLabel = 'Evidențiază: ' + CULORI[c];
    b.setAttribute('aria-pressed', x.id ? x.culoare === c : false);
    b.onclick = () => { ascundePop(); getSelection().removeAllRanges(); puneInsemnare({...x, culoare: c}); };
    copii.push(b);
  }
  buton(x.nota ? 'Vezi nota' : 'Notă', () => { getSelection().removeAllRanges(); noteaza(x); });
  buton('Întreabă', () => intreabaDespre(x));
  buton('Explică', () => intreabaDespre(x, true));
  buton('Copiază', () => copiaza(x.text));
  if (x.id) buton('Șterge', () => stergeInsemnare(x.id));
  p.replaceChildren(...copii); p.hidden = false;
  const q = $('cursuri').getBoundingClientRect(), w = p.offsetWidth, h = p.offsetHeight;
  p.style.left = Math.max(6, Math.min(q.width - w - 6, r.left + r.width / 2 - w / 2 - q.left)) + 'px';
  p.style.top = (r.top - h - 8 > q.top + 50 ? r.top - h - 8 : Math.min(r.bottom + 8, q.bottom - h - 8)) - q.top + 'px';
}
function ascundePop() { $('c-pop').hidden = true; }
// Opens the conversation with the passage quoted: the reader writes the question, or (acum) asks for an explanation at once.
function intreabaDespre(x, acum) {
  getSelection().removeAllRanges();
  const citat = `„${scurt(x.text)}” (${x.adresa})`;
  intreabaAsistentul(acum ? `Explică-mi pe înțeles acest fragment din curs: ${citat}` : citat, acum, 'curs');
}
$('c-intreaba').onclick = () => pagina && intreabaAsistentul(`Despre pagina „${pagina.lista[pagina.i].titlu}” (${pagina.adresa}): `, false, 'curs');
const laSelectie = () => setTimeout(() => { const x = pagina && !$('cursuri').hidden && dinSelectie(); if (x) pop(x, x.dreptunghi); }, 0);
let dinText = false;        // the mouse was pressed in the text
document.addEventListener('mouseup', e => { if (e.button === 0 && dinText) laSelectie(); dinText = false; });
$('c-text').addEventListener('keyup', e => { if (e.shiftKey) laSelectie(); });
document.addEventListener('mousedown', e => { dinText = $('c-text').contains(e.target); if (!$('c-pop').contains(e.target)) ascundePop(); });
$('c-pop').onmousedown = e => e.preventDefault();       // keeps the selection
$('c-text').addEventListener('click', e => {
  const m = e.target.closest('[data-insemnare]');
  const x = m && getSelection().isCollapsed && cititor.insemnari.find(y => y.id === m.dataset.insemnare);
  if (x) pop(x, m.getBoundingClientRect());
});

/* ---- list of highlights and bookmarks ---- */
function deseneazaInsemnari() {
  if (!pagina) return;
  const ord = new Map(pagina.lista.map((p, i) => [p.adresa, i])), copii = [];
  const semne = cititor.semne.filter(a => ord.has(a)).sort((a, b) => ord.get(a) - ord.get(b));
  const ins = cititor.insemnari.filter(x => ord.has(x.adresa)).sort((a, b) => ord.get(a.adresa) - ord.get(b.adresa) || a.inceput - b.inceput);
  if (semne.length) copii.push(el('h4', '', 'Semne de carte'), ...semne.map(a => { const b = el('button', 'c-gasit', pagina.lista[ord.get(a)].titlu); b.onclick = () => mergi(a); return b; }));
  if (ins.length) {
    const h = el('h4', '', `Evidențieri și note (${ins.length})`), k = el('button', 'link', 'Copiază tot');
    k.onclick = async () => {
      let t = `# Însemnări: ${pagina.curs.nume}\n`, ultim = '';
      for (const x of ins) {
        if (x.adresa !== ultim) t += `\n## ${pagina.lista[ord.get(x.adresa)].titlu} (${ultim = x.adresa})\n`;
        t += `\n> ${x.text}\n` + (x.nota ? `\n${x.nota}\n` : '');
      }
      await copiaza(t); k.textContent = 'Copiat'; setTimeout(() => k.textContent = 'Copiază tot', 1500);
    };
    h.append(k); copii.push(h);
    let ultim = '';
    for (const x of ins) {
      if (x.adresa !== ultim) copii.push(el('small', 'c-cate', pagina.lista[ord.get(ultim = x.adresa)].titlu));
      const r = el('div', 'c-ins ' + x.culoare), b = el('button'), s = el('button', 'icon');
      b.append(el('span', '', x.text.length > 160 ? x.text.slice(0, 160) + '…' : x.text));
      if (x.nota) b.append(el('em', '', x.nota));
      b.onclick = () => mergi(x.adresa, {insemnare: x.id});
      s.title = s.ariaLabel = 'Șterge'; s.append(svg('M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13'));
      s.onclick = async () => { if (await intreaba(x.nota ? 'Ștergeți evidențierea și nota?' : 'Ștergeți evidențierea?')) stergeInsemnare(x.id); };
      r.append(b, s); copii.push(r);
    }
  }
  $('c-insemnari').replaceChildren(...copii.length ? copii : [el('div', 'q-gol', 'Selectați un text din pagină pentru a-l evidenția sau a-i adăuga o notă. Semnele de carte apar tot aici.')]);
}

/* ---- keyboard ---- */
document.addEventListener('keydown', e => {
  if ($('cursuri').hidden || document.querySelector('dialog[open]')) return;
  if (e.key === 'Escape') return ascundePop();
  if (e.ctrlKey && !e.altKey && e.key.toLowerCase() === 'f') {
    e.preventDefault();
    if (pagina) { lateral(true); fila('cautare'); $('c-cauta').select(); } else $('c-cauta-tot').select();
    return;
  }
  if (!pagina || e.ctrlKey || e.altKey || e.metaKey || e.shiftKey || e.target.closest('input, textarea, select')) return;
  if (e.key === 'ArrowLeft' && pagina.i > 0) $('c-inainte-pag').click();
  if (e.key === 'ArrowRight' && pagina.i < pagina.lista.length - 1) $('c-dupa-pag').click();
});
