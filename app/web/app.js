'use strict';
const $ = id => document.getElementById(id);
const CURSURI = {cga: 'Cunoașterea aeronavei', com: 'Comunicații', la: 'Legislație', met: 'Meteorologie', nav: 'Navigație',
  po: 'Proceduri operaționale', ppz: 'Performanțe și planificare', pu: 'Performanțe umane', pz: 'Principiile zborului', savannah: 'Manual Savannah', ulm: 'Completări ULM',
  chest: 'Chestionar oficial'};
let stare = {}, curent = null, ruleaza = null;      // current conversation id; running request {id, box}

async function api(nume, date = {}) {
  const r = await fetch('/api/' + nume, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(date)});
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(j.eroare || 'Aplicația nu răspunde. Închideți-o și porniți-o din nou.'), {detalii: j.detalii});
  return j;
}
const asteapta = ms => new Promise(r => setTimeout(r, ms));
function arata(id) { for (const x of ['splash', 'conectare', 'app']) $(x).hidden = x !== id; }
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
function svg(d) { const t = document.createElement('template'); t.innerHTML = `<svg viewBox="0 0 24 24"><path d="${d}"/></svg>`; return t.content.firstChild; }
function eroare(cutie, mesaj, detalii) {
  cutie.replaceChildren(el('div', '', mesaj));
  if (detalii) { const d = el('details'); d.append(el('summary', '', 'Detalii tehnice'), detalii); cutie.append(d); }
  cutie.hidden = false;
}

/* ---- rendering ---- */
function randeaza(md, tinta) {
  const formule = [];
  const pune = (tex, bloc) => { formule.push([tex, bloc]); return `${formule.length - 1}`; };
  md = md.replace(/!\[[^\]]*(\]\([^)]*)?$/, '')                         // figure still being written
    .replace(/\$\$([\s\S]+?)\$\$/g, (_, t) => pune(t, true))
    .replace(/\\\[([\s\S]+?)\\\]/g, (_, t) => pune(t, true))
    .replace(/\\\((.+?)\\\)/g, (_, t) => pune(t, false))
    .replace(/(?<![\\$\w])\$(?!\s)([^$\n]{1,200}?)(?<!\s)\$(?!\d)/g, (_, t) => pune(t, false))
    .replace(/\]\(fig:([0-9a-f]{8})\)/g, '](/fig/$1)');
  md = poze(md);
  const t = document.createElement('template');
  t.innerHTML = DOMPurify.sanitize(marked.parse(md, {gfm: true, breaks: false}),
    {FORBID_TAGS: ['style', 'form', 'input', 'button', 'iframe', 'video', 'audio', 'svg', 'math'], FORBID_ATTR: ['style', 'id', 'class', 'srcset']});
  for (const img of t.content.querySelectorAll('img')) {
    if (!/^\/fig\/[0-9a-f]{8}$/.test(img.getAttribute('src') || '')) { img.remove(); continue; }
    const f = el('figure');
    const p = img.parentElement && img.parentElement.tagName === 'P' ? img.parentElement : null;
    img.loading = 'lazy';
    img.replaceWith(f);
    f.append(img);
    if (img.alt) f.append(el('figcaption', '', img.alt));
    img.onerror = () => f.remove();
    img.onclick = () => { $('lupa').firstElementChild.src = img.src; $('lupa').lastElementChild.textContent = img.alt; $('lupa').showModal(); };
    if (p && p.children.length === 1 && !p.textContent.replace(img.alt, '').trim()) p.replaceWith(f);
  }
  for (const a of t.content.querySelectorAll('a')) {
    if (/^https?:/.test(a.getAttribute('href') || '')) { a.target = '_blank'; a.rel = 'noreferrer'; } else a.replaceWith(...a.childNodes);
  }
  const w = document.createTreeWalker(t.content, NodeFilter.SHOW_TEXT), noduri = [];
  while (w.nextNode()) noduri.push(w.currentNode);
  const R = /(\d+)|\b(cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm|chest)\/((?:p\d-)?\d\d)\/(\d\d)\b/g;
  for (const n of noduri) {
    const s = n.nodeValue; let m, i = 0; const bucati = []; R.lastIndex = 0;
    while ((m = R.exec(s))) {
      bucati.push(s.slice(i, m.index)); i = R.lastIndex;
      if (m[1]) {
        const [tex, bloc] = formule[+m[1]], k = el(bloc ? 'div' : 'span');
        try { katex.render(tex, k, {displayMode: bloc, throwOnError: false, trust: false}); } catch { k.textContent = tex; }
        bucati.push(k);
      } else {
        const b = el('button', 'sursa', `${CURSURI[m[2]]} · ${m[3].replace('p1-', 'partea 1, ').replace('p2-', 'partea 2, ')}/${m[4]}`);
        const adresa = m[0]; b.title = 'Deschide pagina din curs'; b.onclick = () => deschidePagina(adresa); bucati.push(b);
      }
    }
    if (i) { bucati.push(s.slice(i)); n.replaceWith(...bucati); }
  }
  tinta.replaceChildren(t.content);
}
// Copilot CLI names a figure by its file (AR-…/<32 hex>_img.jpg): show the picture.
const POZA_LINK = /!?\[([^\]\n]*)\]\(<?(?:[^\n()<>]|\([^\n()]*\))*?([0-9a-f]{8})[0-9a-f]{24}_img\.jpg>?(?:\s+"[^"\n]*")?\)/g;
const POZA_COD = /`[^\n`]*?([0-9a-f]{8})[0-9a-f]{24}_img\.jpg`/g;
const POZA_CALE = /(?:\.{0,2}\/)*(?:AR-|Savannah\/)[^\n|`<>[\]]*?([0-9a-f]{8})[0-9a-f]{24}_img\.jpg/g;
function poze(md) {
  return md.replace(POZA_LINK, '![$1](/fig/$2)').replace(POZA_COD, '![](/fig/$1)').replace(POZA_CALE, '![](/fig/$1)');
}
// Pictures of the pages cited in an answer, under it; drawn only when opened.
async function figuri(text, cutie) {
  const adrese = [...new Set([...text.matchAll(/\b(?:cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm)\/(?:p\d-)?\d\d\/\d\d\b/g)].map(m => m[0]))];
  if (!adrese.length) return;
  let f;
  try { f = await api('figuri', {adrese, text}); } catch { return; }
  const are = new Set([...poze(text).replaceAll('(fig:', '(/fig/').matchAll(/\]\(\/fig\/([0-9a-f]{8})\)/g)].map(m => m[1]));
  f = f.filter(x => !are.has(x.id));                    // the model already showed these
  const md = l => l.map(x => `![${x.legenda.replace(/[[\]\n]/g, ' ')}](fig:${x.id})`).join('\n\n');
  // The model showed none: the ones next to the paragraphs it used are part of the answer.
  const langa = are.size ? [] : f.filter(x => x.paragraf);
  if (langa.length) { const c = el('div', 'text figuri-raspuns'); randeaza(md(langa), c); cutie.querySelector('.text').after(c); f = f.filter(x => !x.paragraf); }
  if (!f.length) return;
  const d = el('details', 'figuri'), g = el('div');
  d.append(el('summary', '', `Alte figuri din paginile citate (${f.length})`), g);
  if (!are.size && !langa.length) d.firstChild.textContent = `Figuri din paginile citate (${f.length})`;
  d.addEventListener('toggle', () => randeaza(md(f), g), {once: true});
  cutie.append(d);
}
async function deschidePagina(adresa) {
  let p = {};
  try { p = await api('pagina', {adresa}); } catch {}
  $('b-citeste').hidden = !p.titlu || adresa.startsWith('chest/');
  $('b-citeste').onclick = () => { $('panou').hidden = true; citeste(adresa); };
  $('panou-curs').textContent = p.curs || '';
  $('panou-titlu').textContent = p.titlu || 'Pagina nu a fost găsită';
  randeaza(p.text || 'Adresa indicată nu există în cursuri.', $('panou-text'));
  $('panou').hidden = false; $('panou-text').scrollTop = 0;
}

/* ---- start and sign-in ---- */
async function porneste() {
  for (;;) {
    try { stare = await api('stare'); } catch (e) { stare = {eroare: e.message, detalii: e.detalii}; }
    if (stare.eroare) {
      $('splash-text').textContent = stare.eroare + ' Închideți aplicația și încercați din nou.';
      $('splash-detalii').textContent = stare.detalii || ''; $('splash-detalii').hidden = !stare.detalii;
      return arata('splash');
    }
    if (stare.pornit) break;
    await asteapta(400);
  }
  tema(stare.setari.tema);
  stare.conectat ? intra() : arataConectare();
}
const pasStart = v => { $('pas-start').hidden = !v; $('pas-asteptare').hidden = v; };
function arataConectare() {
  arata('conectare'); pasStart(true); inapoi = null; $('b-inapoi').hidden = true;
  const s = stare.setari;
  $('l-ghe').hidden = s.gazda_fixa; $('c-ghe').checked = !!s.gazda; $('i-gazda').value = s.gazda; $('i-gazda').hidden = s.gazda_fixa || !s.gazda;
  if (s.gazda_fixa) $('b-conectare').textContent = 'Conectare la ' + s.gazda;
}
const NUME = {github: 'GitHub Copilot', chatgpt: 'ChatGPT'};
async function conecteaza(furnizor, metoda) {
  const gpt = furnizor === 'chatgpt';
  $('eroare-conectare').hidden = true;
  const gazda = gpt ? 'chatgpt.com' : stare.setari.gazda_fixa ? stare.setari.gazda : $('c-ghe').checked ? $('i-gazda').value.trim() : 'github.com';
  if (!gazda) { eroare($('eroare-conectare'), 'Scrieți adresa GitHub a companiei, de exemplu firma.ghe.com.'); return $('i-gazda').focus(); }
  $('b-deschide').textContent = gpt ? 'Deschide pagina ChatGPT' : 'Deschide pagina GitHub';
  pasStart(false); $('asteptare-text').textContent = 'Se pregătește conectarea…';
  for (const x of ['cod', 'b-deschide', 'b-acord']) $(x).hidden = true;
  let l;
  try { l = await api('conectare', {furnizor, gazda, metoda}); } catch (e) { l = {stare: 'eroare', mesaj: e.message, detalii: e.detalii}; }
  for (;;) {
    if (l.stare === 'browser' && gpt) $('asteptare-text').textContent = 'S-a deschis browserul. Conectați-vă la ChatGPT ca de obicei (Google, Microsoft, Apple sau e-mail), alegeți contul și permiteți folosirea planului, apoi reveniți aici.';
    else if (l.stare === 'browser') $('asteptare-text').textContent = 'S-a deschis browserul. Alegeți contul GitHub (personal sau de companie) și aprobați accesul, apoi reveniți aici.' + (gazda === 'github.com' ? '' : ` Dacă pagina nu se deschide, verificați adresa „${gazda}” și conexiunea (VPN).`);
    if (l.stare === 'cod') { $('asteptare-text').textContent = 'Scrieți acest cod în pagina GitHub care s-a deschis:'; $('cod-valoare').value = l.cod; }
    if (l.stare === 'verificare') $('asteptare-text').textContent = `Se verifică accesul la ${NUME[furnizor]}…`;
    if (l.stare === 'acord') $('asteptare-text').textContent = 'Windows nu poate păstra parola în seif. Salvați conectarea într-un fișier din profilul dvs.?';
    $('cod').hidden = l.stare !== 'cod'; $('b-deschide').hidden = !['cod', 'browser'].includes(l.stare); $('b-acord').hidden = l.stare !== 'acord';
    if (l.stare === 'gata') { await porneste(); if (gpt && !$('app').hidden) primaData(); return; }
    if (l.stare === 'nimic') return pasStart(true);
    if (l.stare === 'eroare') { pasStart(true); return eroare($('eroare-conectare'), l.mesaj, l.detalii); }
    await asteapta(700);
    try { l = await api('conectare_stare'); } catch {}
  }
}
$('b-conectare').onclick = () => conecteaza('github', 'web');
$('b-cod').onclick = () => conecteaza('github', 'cod');
$('b-chatgpt').onclick = () => conecteaza('chatgpt', 'web');
$('b-inapoi').onclick = () => schimba(inapoi);
// Asked for by OpenAI's guidelines: once, after the first sign-in with a plan.
async function primaData() {
  if (localStorage.getItem('chatgpt-anuntat')) return;
  localStorage.setItem('chatgpt-anuntat', '1');
  await intreaba('Folosiți planul ChatGPT. Întrebările din aplicație consumă din planul sau creditele dvs.; consumul se vede și se limitează în setările ChatGPT.');
}
let inapoi = null;      // the connected subscription the user came from
async function schimba(furnizor) {
  if (ruleaza) { $('s-furnizor').value = stare.setari.furnizor; return intreaba('Așteptați sfârșitul răspunsului, apoi schimbați abonamentul.'); }
  const vechi = stare.conectat ? stare.setari.furnizor : null;
  await api('setari', {furnizor});
  $('meniu').hidden = true;
  await porneste();
  if (!stare.conectat && vechi) { inapoi = vechi; $('b-inapoi').hidden = false; $('b-inapoi').textContent = 'Înapoi la ' + NUME[vechi]; }
}
$('c-ghe').onchange = e => { $('i-gazda').hidden = !e.target.checked; if (e.target.checked) $('i-gazda').focus(); };
$('b-anulare').onclick = () => api('conectare_anulare');
$('b-deschide').onclick = () => api('deschide');
$('b-acord').onclick = () => api('conectare_acord', {da: true});
$('b-copiaza-cod').onclick = async e => { const b = e.target; await copiaza($('cod-valoare').value); b.textContent = 'Copiat'; };
async function copiaza(t) {
  try { await navigator.clipboard.writeText(t); } catch {
    const x = el('textarea'); x.value = t; document.body.append(x); x.select(); document.execCommand('copy'); x.remove();
  }
}

/* ---- main screen ---- */
function tema(t) {
  const d = matchMedia('(prefers-color-scheme: dark)').matches;
  document.documentElement.dataset.tema = t === 'auto' ? (d ? 'dark' : 'light') : t;
  $('s-tema').value = t;
}
matchMedia('(prefers-color-scheme: dark)').onchange = () => stare.setari && tema(stare.setari.tema);
async function intra() {
  arata('app');
  $('cont-nume').textContent = stare.cont; $('cont-initiala').textContent = (stare.cont || '?')[0].toUpperCase();
  $('b-cont').title = `${stare.cont} (${stare.gazda})`;
  $('s-furnizor').value = stare.setari.furnizor; $('plan-chatgpt').hidden = stare.setari.furnizor !== 'chatgpt';
  nou(); lista();
  const cheie = cheieModel();
  let gata = false;
  try {
    const m = await api('modele');
    if (cheie !== cheieModel()) return;         // the subscription was changed meanwhile
    $('s-model').replaceChildren(new Option('Implicit (recomandat)', 'auto'), ...m.map(x => new Option(x.nume, x.id))); gata = true;
  } catch {}
  $('s-model').value = stare.setari[cheie];
  if (!$('s-model').value) { $('s-model').value = 'auto'; if (gata) api('setari', {[cheie]: 'auto'}); }
}
const cheieModel = () => stare.setari.furnizor === 'chatgpt' ? 'model_chatgpt' : 'model';
let toate = [];
async function lista() { try { toate = await api('conversatii'); } catch { return; } deseneazaLista(); }
function deseneazaLista() {
  const q = $('i-cauta').value.trim().toLowerCase(), azi = new Date().setHours(0, 0, 0, 0) / 1000, copii = [];
  let grup = '';
  for (const c of toate.filter(c => c.titlu.toLowerCase().includes(q))) {
    const g = c.data >= azi ? 'Azi' : c.data >= azi - 86400 ? 'Ieri' : c.data >= azi - 7 * 86400 ? 'Ultimele 7 zile' : 'Mai vechi';
    if (g !== grup) copii.push(el('h3', '', grup = g));
    const r = el('div', 'conv' + (c.id === curent ? ' activ' : '')), b = el('button', '', c.titlu);
    b.title = c.titlu; b.onclick = () => deschide(c.id);
    const e = el('button', 'icon'), s = el('button', 'icon');
    e.title = e.ariaLabel = 'Redenumește'; e.append(svg('M4 20h4L19 9l-4-4L4 16z'));
    e.onclick = async () => { const t = await intreaba('Numele conversației', c.titlu); if (t) { await api('redenumire', {id: c.id, titlu: t}); lista(); } };
    s.title = s.ariaLabel = 'Șterge'; s.append(svg('M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13'));
    s.onclick = async () => { if (await intreaba(`Ștergeți conversația „${c.titlu}”?`)) { await api('stergere', {id: c.id}); if (c.id === curent) nou(); lista(); } };
    r.append(b, e, s); copii.push(r);
  }
  $('lista').replaceChildren(...copii);
}
$('i-cauta').oninput = deseneazaLista;
function intreaba(text, valoare) {
  const d = $('intreaba'), i = d.querySelector('input');
  d.querySelector('p').textContent = text; i.hidden = valoare === undefined; i.value = valoare || '';
  d.returnValue = ''; d.showModal();
  if (!i.hidden) i.select();
  return new Promise(r => d.addEventListener('close', () => r(d.returnValue === 'da' && (i.hidden || i.value.trim())), {once: true}));
}
// Enter in the name field must mean OK, not the first button of the form.
$('intreaba').querySelector('input').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); $('intreaba').close('da'); } };
function nou() {
  vedere('chat'); curent = null; $('mesaje').replaceChildren(); $('gol').hidden = false; $('panou').hidden = true; deseneazaLista(); butoane(); $('i-text').focus();
}
async function deschide(id) {
  vedere('chat');
  if (id === curent) return;
  let c;
  try { c = await api('conversatie', {id}); } catch { return; }
  if (!c.mesaje) return lista();
  curent = id; $('gol').hidden = true;
  const m = $('mesaje'); m.replaceChildren();
  for (const x of c.mesaje) x.rol === 'user' ? adaugaUser(x.text) : adaugaRaspuns(x.text);
  if (ruleaza && ruleaza.id === id) m.append(ruleaza.box);
  else if (c.lucru) { m.append(el('div', 'pasi lucru', 'Scriu răspunsul…')); urmareste(id); }
  else if (c.mesaje.length && c.mesaje.at(-1).rol === 'user') reia(c.mesaje.at(-1).text);
  deseneazaLista(); butoane(); jos(true);
}
// An answer that was being written when the window was reloaded.
async function urmareste(id) {
  while (curent === id) {
    await asteapta(1200);
    const c = await api('conversatie', {id}).catch(() => ({}));
    if (!c.lucru) { if (curent === id) { curent = null; deschide(id); } return; }
  }
}
$('b-nou').onclick = nou;
function adaugaUser(t) { const d = el('div', 'msg user'); d.append(el('div', '', t)); $('mesaje').append(d); return d; }
function adaugaRaspuns(t) {
  const d = el('div', 'msg'), c = el('div', 'text'); randeaza(t, c); d.append(c, unelte(t)); $('mesaje').append(d); figuri(t, d); return d;
}
function unelte(t) {
  const u = el('div', 'unelte'), b = el('button', '', 'Copiază');
  b.onclick = async () => { await copiaza(t.replace(/!\[([^\]]*)\]\([^)]*\)\n*/g, '')); b.textContent = 'Copiat'; setTimeout(() => b.textContent = 'Copiază', 1500); };
  u.append(b); return u;
}
function reia(text, cutie) {
  const u = el('div', 'unelte'), b = el('button', '', 'Încearcă din nou');
  const tinta = cutie || el('div', 'msg');
  b.onclick = () => { if (ruleaza) return; tinta.remove(); trimite(text, true); };
  u.append(b); tinta.append(u);
  if (!cutie) $('mesaje').append(tinta);
}
const flux = $('flux');
const laFinal = () => flux.scrollHeight - flux.scrollTop - flux.clientHeight < 90;
function jos(forta) { if (forta) flux.scrollTop = flux.scrollHeight; $('b-jos').hidden = laFinal(); }
flux.onscroll = () => $('b-jos').hidden = laFinal();
$('b-jos').onclick = () => jos(true);
function butoane() {
  const aici = ruleaza && ruleaza.id === curent;
  $('b-opreste').hidden = !aici; $('b-trimite').hidden = !!aici; $('b-trimite').disabled = !!ruleaza || !$('i-text').value.trim();
}

async function trimite(text, repeta) {
  $('gol').hidden = true;
  if (!repeta) adaugaUser(text);
  const box = el('div', 'msg'), pasi = el('div', 'pasi lucru', 'Mă gândesc…'), corp = el('div', 'text');
  box.append(pasi, corp); $('mesaje').append(box); jos(true);
  const r = ruleaza = {id: curent, box};
  butoane();
  let txt = '', cadru = 0, gata = false;
  const deseneaza = () => {
    cadru = 0; const f = laFinal(); randeaza(txt, corp);
    if (box.isConnected) jos(f);
  };
  const ev = e => {
    if (e.t === 'id') { const nou = curent === r.id; r.id = e.id; if (nou) curent = e.id; lista(); butoane(); }
    else if (e.t === 'pas') { const f = laFinal(); pasi.textContent = e.v; jos(f); }
    else if (e.t === 'sterge') txt = '';
    else if (e.t === 'delta') { txt += e.v; if (txt.trim()) pasi.textContent = 'Scriu răspunsul…'; }
    else if (e.t === 'gata') { gata = true; txt = e.v || txt; pasi.remove(); deseneaza(); if (txt) { box.append(unelte(txt)); figuri(txt, box); } if (e.oprit) box.append(el('div', 'pasi', 'Răspuns oprit.')); if (!txt) reia(text, box); }
    else if (e.t === 'eroare') { gata = true; pasi.remove(); corp.replaceChildren(); const d = el('div', 'error'); eroare(d, e.v, e.detalii); box.append(d); reia(text, box); }
    if (!gata && !cadru && (e.t === 'delta' || e.t === 'sterge')) cadru = requestAnimationFrame(deseneaza);
  };
  try {
    const resp = await fetch('/api/chat', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id: curent, text, repeta})});
    if (!resp.ok) throw new Error((await resp.json().catch(() => ({}))).eroare === 'ocupat' ? 'Răspunsul anterior nu s-a terminat încă.' : 'Aplicația nu răspunde.');
    const c = resp.body.pipeThrough(new TextDecoderStream()).getReader();
    let rest = '';
    for (;;) {
      const {value, done} = await c.read();
      if (done) break;
      const l = (rest + value).split('\n'); rest = l.pop();
      for (const x of l) if (x) ev(JSON.parse(x));
    }
    if (!gata) throw new Error('Răspunsul s-a întrerupt.');
  } catch (e) { if (!gata) ev({t: 'eroare', v: e.message}); }
  cancelAnimationFrame(cadru);
  ruleaza = null; butoane(); lista();
  if (box.isConnected) jos(laFinal());
}

/* ---- Chestionar ---- */
let quiz = null, sursa = 'oficiale';
const alegeri = {}, deschise = new Set();       // question key -> chosen option; open categories
const norm = t => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
function vedere(v) {
  if (v !== 'cursuri') { retinePozitia(); ascundePop(); }
  for (const x of ['cursuri', 'chestionar', 'chat']) $(x).hidden = x !== v;
  $('b-cursuri').classList.toggle('activ', v === 'cursuri');
  $('b-chestionar').classList.toggle('activ', v === 'chestionar');
  if (innerWidth <= 860) bara(false);
}
$('b-chestionar').onclick = async () => {
  $('panou').hidden = true; vedere('chestionar');
  if (!quiz) {
    $('q-lista').replaceChildren(el('div', 'q-gol', 'Se încarcă…'));
    try { quiz = await api('chestionar'); } catch (e) { return $('q-lista').replaceChildren(el('div', 'q-gol', e.message)); }
    const total = s => s.categorii.reduce((n, c) => n + c.intrebari.length, 0);
    $('q-surse').replaceChildren(...quiz.map(s => {
      const b = el('button', '', `${s.nume} (${total(s)})`);
      b.setAttribute('role', 'tab'); b.dataset.id = s.id;
      b.onclick = () => { sursa = s.id; deseneazaChestionar(); $('chestionar').scrollTop = 0; };
      return b;
    }));
  }
  deseneazaChestionar();
};
const numar = n => n === 1 ? '1 întrebare' : n % 100 >= 20 || n % 100 === 0 ? `${n} de întrebări` : `${n} întrebări`;
function deseneazaChestionar() {
  if (!quiz) return;
  const s = quiz.find(x => x.id === sursa), cuv = norm($('q-cauta').value).split(/\s+/).filter(Boolean), copii = [];
  for (const b of $('q-surse').children) b.setAttribute('aria-selected', b.dataset.id === sursa);
  $('q-nota').textContent = s.nota;
  for (const c of s.categorii) {
    const gasite = c.intrebari.filter(q => { const t = norm(q.text + ' ' + q.variante.join(' ')); return cuv.every(w => t.includes(w)); });
    if (!gasite.length) continue;
    const cheie = `${sursa}/${c.nr}`, d = el('details', 'q-cat'), h = el('summary'), g = el('div');
    h.append(el('span', '', c.nume), el('small', '', numar(gasite.length)));
    d.append(h, g);
    const umple = () => { if (!g.firstChild) g.append(...gasite.map(q => intrebare(q, `${sursa}/${q.nr}`))); };
    d.open = cuv.length > 0 || deschise.has(cheie);
    if (d.open) umple();
    h.onclick = () => { if (!cuv.length) d.open ? deschise.delete(cheie) : deschise.add(cheie); umple(); };
    copii.push(d);
  }
  $('q-lista').replaceChildren(...copii.length ? copii : [el('div', 'q-gol', 'Nicio întrebare găsită.')]);
}
function intrebare(q, cheie) {
  const d = el('div', 'q'), t = el('div', 'q-text'), v = el('div');
  t.append(el('small', '', q.nr.replace(/^N/, '')), q.text); d.append(t, v);
  const arata = () => {
    const ales = alegeri[cheie], vezi = ales !== undefined || $('q-arata').checked;
    v.replaceChildren(...q.variante.map((x, i) => {
      const b = el('button', 'q-v'); b.append(el('b', '', 'abcde'[i] + ')'), el('span', '', x));
      b.disabled = vezi;
      if (vezi && i === q.corect) { b.classList.add('bun'); b.append(el('i', '', i === ales ? '✓ Corect' : '✓ Răspuns corect')); }
      else if (i === ales) { b.classList.add('rau'); b.append(el('i', '', '✗ Greșit')); }
      b.onclick = () => { alegeri[cheie] = i; arata(); };
      return b;
    }));
    if (vezi && q.nota) v.append(el('div', 'q-meta', 'Atenție: ' + q.nota));
  };
  arata();
  if (q.detalii) d.append(el('div', 'q-meta', q.detalii));
  return d;
}
$('q-cauta').oninput = deseneazaChestionar;
$('q-arata').onchange = deseneazaChestionar;
$('q-reia').onclick = () => { for (const k in alegeri) delete alegeri[k]; deseneazaChestionar(); };

/* ---- input ---- */
const camp = $('i-text');
const inaltime = () => { camp.style.height = 'auto'; camp.style.height = camp.scrollHeight + 'px'; butoane(); };
camp.oninput = inaltime;
camp.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('compune').requestSubmit(); } };
$('compune').onsubmit = e => {
  e.preventDefault();
  const t = camp.value.trim();
  if (!t || ruleaza) return;
  camp.value = ''; inaltime(); trimite(t);
};
$('b-opreste').onclick = () => ruleaza && api('opreste', {id: ruleaza.id});
function bara(v) { $('app').classList.toggle('ingust', !v); $('b-arata').hidden = v; }
$('b-ascunde').onclick = () => bara(false);
$('b-arata').onclick = () => bara(true);
if (innerWidth <= 860) bara(false);
$('b-panou').onclick = () => $('panou').hidden = true;
$('lupa').onclick = () => $('lupa').close();
$('b-cont').onclick = e => { e.stopPropagation(); $('meniu').hidden = !$('meniu').hidden; };
document.addEventListener('click', e => { if (!$('meniu').contains(e.target)) $('meniu').hidden = true; });
document.addEventListener('keydown', e => { if (e.key === 'Escape') { $('meniu').hidden = true; if (!document.querySelector('dialog[open]')) $('panou').hidden = true; } });
$('s-model').onchange = async e => stare.setari = await api('setari', {[cheieModel()]: e.target.value});
$('s-furnizor').onchange = e => schimba(e.target.value);
$('s-tema').onchange = async e => { stare.setari = await api('setari', {tema: e.target.value}); tema(stare.setari.tema); };
$('b-deconectare').onclick = async () => {
  if (!await intreaba(`Vă deconectați de la ${NUME[stare.setari.furnizor].replace(' Copilot', '')}? Conversațiile rămân pe acest calculator.`)) return;
  try { await api('deconectare'); } catch (e) { return intreaba('Deconectarea nu a reușit: ' + e.message); }
  $('splash-text').textContent = 'Se pornește…'; arata('splash'); porneste();
};
porneste();
