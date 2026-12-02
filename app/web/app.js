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
// What goes wrong in the page itself reaches the journal too.
function noteaza_eroare(mesaj, unde) { fetch('/api/jurnal', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({mesaj: String(mesaj), unde})}).catch(() => {}); }
addEventListener('error', e => noteaza_eroare(e.message, `${(e.filename || '').split('/').pop()}:${e.lineno}`));
addEventListener('unhandledrejection', e => noteaza_eroare(e.reason && (e.reason.stack || e.reason.message) || e.reason, 'promise'));
// One press: a file on the Desktop, shown in Explorer; the text can also be copied.
async function salveazaJurnal() {
  let r;
  try { r = await api('jurnal_export'); } catch (e) { return intreaba('Log-ul nu a putut fi salvat: ' + e.message); }
  const d = $('jurnal-gata');
  d.querySelector('h2').textContent = r.fisier ? 'Log-ul a fost salvat' : 'Log-ul nu a putut fi salvat ca fișier';
  d.querySelector('p').textContent = r.fisier
    ? `Fișierul „${r.nume}” este pe ${r.folder === 'Desktop' ? 'Desktop' : 'calculator, în ' + r.folder}. Trimiteți-l (de exemplu pe e-mail) persoanei care v-a dat aplicația. Nu conține parole.`
    : 'Apăsați „Copiază textul” și lipiți-l într-un e-mail către persoana care v-a dat aplicația.';
  $('b-jurnal-copiaza').textContent = 'Copiază textul';
  $('b-jurnal-copiaza').onclick = async () => { await copiaza(r.text); $('b-jurnal-copiaza').textContent = 'Copiat'; };
  d.showModal();
}
for (const b of document.querySelectorAll('.jurnal')) b.onclick = () => { $('meniu').hidden = true; salveazaJurnal(); };
$('b-jurnal-folder').onclick = () => { $('meniu').hidden = true; api('jurnal_folder'); };
// The last run ended without closing normally (a crash, or the computer turned off): offer the report once.
async function anuntaCadere() {
  const d = $('cadere'); d.returnValue = ''; d.showModal();
  await new Promise(r => d.addEventListener('close', r, {once: true}));
  api('cadere_vazuta').catch(() => {});
  if (d.returnValue === 'salveaza') salveazaJurnal();
}
function arata(id) { for (const x of ['splash', 'conectare', 'app']) $(x).hidden = x !== id; }
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
function svg(d) { const t = document.createElement('template'); t.innerHTML = `<svg viewBox="0 0 24 24"><path d="${d}"/></svg>`; return t.content.firstChild; }
function eroare(cutie, mesaj, detalii) {
  cutie.replaceChildren(el('div', '', mesaj));
  if (detalii) { const d = el('details'); d.append(el('summary', '', 'Detalii tehnice'), detalii); cutie.append(d); }
  cutie.hidden = false;
}

/* ---- rendering ---- */
// An answer names each course page once: the model cites a page after every paragraph and again in a final „Surse:"
// line, and the card „Surse din curs" lists them all under the answer. Later repeats are dropped, then what is left
// empty: „()" and a „Surse:" line with no page.
const ADRESA = String.raw`\b(?:cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm)\/(?:p\d-)?\d\d\/\d\d\b`;
const GRUP_ADRESE = new RegExp(`${ADRESA}(?:[ \t]*[,;][ \t]*${ADRESA})*`, 'g');
function oSinguraData(md) {
  const vazute = new Set();
  return md.replace(GRUP_ADRESE, g => g.split(/[ \t]*[,;][ \t]*/).filter(a => !vazute.has(a) && vazute.add(a)).join(', '))
    .replace(/[ \t]*\([ \t]*\)/g, '')
    .replace(/^[ \t>*_-]*Surs[ăaei]\w*(?:[ \t]+din[ \t]+curs\w*)?[ \t]*:?[ \t*_]*[.;,]?[ \t*_]*$/gmi, '');
}
function randeaza(md, tinta, raspuns) {
  if (raspuns) md = oSinguraData(md);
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
  const R = /(\d+)|\b(cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm)\/((?:p\d-)?\d\d)\/(\d\d)\b/g;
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
        const adresa = m[0]; b.title = 'Deschide pagina din curs'; b.dataset.adresa = adresa;
        b.onclick = () => deschidePagina(adresa, b.closest('.msg') && b.closest('.msg').raspuns); bucati.push(b);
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
// „Surse din curs" under an answer: course, chapter, page, section of each cited page; a press opens it beside,
// with the paragraphs the answer comes from highlighted. A new answer opens the first one by itself (deschide).
const ADRESE_CURS = /\b(?:cga|com|la|met|nav|po|ppz|pu|pz|savannah|ulm)\/(?:p\d-)?\d\d\/\d\d\b/g;
async function surse(text, cutie, deschide) {
  const adrese = [...new Set(text.match(ADRESE_CURS) || [])];
  if (!adrese.length) return;
  let s = [];
  try { s = await api('surse', {adrese, text}); } catch { return; }
  if (!s.length || !cutie.isConnected) return;
  const d = el('div', 'surse');
  d.append(el('div', 'surse-titlu', s.length > 1 ? 'Surse din curs' : 'Sursa din curs'));
  for (const x of s) {
    const b = el('button', 'sursa-carte'); b.dataset.adresa = x.adresa; b.title = 'Arată pagina din curs, cu paragrafele evidențiate';
    const t = el('span', 'sc-text');
    t.append(el('b', '', x.curs), el('span', '', `${x.capitol.replace(/^[\d.]+\s*/, '')} › ${x.titlu.replace(/^[\d.]+\s*/, '')}`));
    if (x.sectiune) t.append(el('span', 'sc-sectiune', x.sectiune));
    const n = x.evidentiate.length;
    b.append(t, el('span', 'sc-actiune', n ? (n === 1 ? 'Arată paragraful' : `Arată cele ${n} paragrafe`) : 'Deschide pagina'));
    b.onclick = () => deschidePagina(x.adresa, text);
    d.append(b);
    for (const v of cutie.querySelectorAll('.text .sursa'))         // the codes in the text get the page's name too
      if (v.dataset.adresa === x.adresa) v.textContent = `${x.curs} › ${x.titlu.replace(/^[\d.]+\s*/, '')}`;
  }
  const f = laFinal(), u = cutie.querySelector(':scope > .unelte');
  u ? cutie.insertBefore(d, u) : cutie.append(d);
  if (deschide && innerWidth >= 1100 && !$('chat').hidden) await deschidePagina(s[0].adresa, text);    // narrower: it would cover the chat
  if (f) jos(true);
}
let panouAdresa = '', panouEvid = [], panouPoz = 0;
// The page beside the conversation, block by block (split as knowledge.BLOCKS splits it), so that the blocks the
// answer was written from can be highlighted and reached with ‹ ›.
async function deschidePagina(adresa, raspuns) {
  let p = {}; panouAdresa = adresa;
  try { p = await api('pagina', raspuns ? {adresa, text: raspuns} : {adresa}); } catch {}
  $('b-citeste').hidden = !p.titlu || /^(chest|ulm)\//.test(adresa);
  $('b-citeste').onclick = () => { $('panou').hidden = true; citeste(adresa); };
  $('panou-curs').textContent = [p.curs, p.capitol && p.capitol !== p.titlu ? p.capitol : ''].filter(Boolean).join(' › ');
  $('panou-titlu').textContent = p.titlu || 'Pagina nu a fost găsită';
  const tinta = $('panou-text'), evid = new Set(p.evidentiate || []);
  tinta.replaceChildren();
  if (!p.text) randeaza('Adresa indicată nu există în cursuri.', tinta);
  else p.text.split(/\n\s*\n/).forEach((b, i) => {
    const d = el('div', 'bloc' + (evid.has(i) ? ' evidentiat' : '')); randeaza(b, d); tinta.append(d);
  });
  panouEvid = [...tinta.querySelectorAll('.evidentiat')]; panouPoz = 0;
  $('panou-nav').hidden = !panouEvid.length;
  for (const b of document.querySelectorAll('.sursa-carte')) b.classList.toggle('activ', b.dataset.adresa === adresa && !!raspuns);
  $('panou').hidden = false; tinta.scrollTop = 0;
  mergiLa(0);
}
function mergiLa(i) {
  if (!panouEvid.length) return;
  panouPoz = (i + panouEvid.length) % panouEvid.length;
  panouEvid.forEach((b, j) => b.classList.toggle('curent', j === panouPoz));
  $('panou-poz').textContent = panouEvid.length > 1 ? `${panouPoz + 1} din ${panouEvid.length}` : '';
  $('panou-inapoi').hidden = $('panou-inainte').hidden = panouEvid.length < 2;
  const t = $('panou-text'), b = panouEvid[panouPoz];
  t.scrollTo({top: t.scrollTop + b.getBoundingClientRect().top - t.getBoundingClientRect().top - 24, behavior: 'smooth'});
}
$('panou-inapoi').onclick = () => mergiLa(panouPoz - 1);
$('panou-inainte').onclick = () => mergiLa(panouPoz + 1);
// Widths dragged at an edge and kept for next time: the source panel (left edge) and the sidebar (right edge).
// Double-click on the handle = the initial width.
function redimensionabil(maner, variabila, cheie, latime, clasa) {
  const m = $(maner), rad = document.documentElement.style, pune = w => rad.setProperty(variabila, `${Math.round(w)}px`);
  const salvat = +localStorage.getItem(cheie); if (salvat) pune(salvat);
  m.onpointerdown = e => {
    m.setPointerCapture(e.pointerId); document.body.classList.add('trage', clasa);
    m.onpointermove = ev => pune(latime(ev.clientX));
  };
  m.onpointerup = m.onlostpointercapture = () => {
    m.onpointermove = null; document.body.classList.remove('trage', clasa);
    const w = parseInt(rad.getPropertyValue(variabila)); if (w) localStorage.setItem(cheie, w);
  };
  m.ondblclick = () => { rad.removeProperty(variabila); localStorage.removeItem(cheie); };
}
redimensionabil('panou-maner', '--panou', 'panou-latime', x => Math.min(Math.max(innerWidth - x, 420), innerWidth - 640), 'trage-panou');
redimensionabil('bara-maner', '--bara', 'bara-latime', x => Math.min(Math.max(x - $('bara').getBoundingClientRect().left, 220), 480), 'trage-bara');

/* ---- start and sign-in ---- */
async function porneste() {
  for (;;) {
    try { stare = await api('stare'); } catch (e) { stare = {eroare: e.message, detalii: e.detalii}; }
    if (stare.eroare) {
      $('splash-text').textContent = stare.eroare + ' Închideți aplicația și încercați din nou.';
      $('splash-detalii').textContent = stare.detalii || ''; $('splash-detalii').hidden = !stare.detalii; $('b-jurnal-splash').hidden = false;
      return arata('splash');
    }
    if (stare.pornit) break;
    await asteapta(400);
  }
  tema(stare.setari.tema);
  stare.conectat ? intra() : arataConectare();
  if (stare.cadere) anuntaCadere();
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
    if (l.stare === 'browser' && gpt) $('asteptare-text').textContent = 'S-a deschis browserul. Conectați-vă la ChatGPT ca de obicei (Google, Microsoft, Apple sau e-mail), alegeți contul și apăsați „Continuă”, apoi reveniți aici. Fereastra aplicației trece singură mai departe.';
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
  await intreaba('Folosiți planul ChatGPT. Întrebările din aplicație consumă din planul sau creditele dvs.; cât s-a folosit se vede sub caseta de întrebare, iar aplicația vă anunță la 50, 75 și 90%.');
}
let inapoi = null;      // the connected subscription the user came from
async function schimba(furnizor) {
  if (ruleaza) { $('s-furnizor').value = stare.setari.furnizor; return intreaba('Așteptați finalizarea răspunsului, apoi schimbați abonamentul.'); }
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
// Two themes: light (the default) and dark. Any other saved value (older versions had more) means light.
function tema(t) {
  t = t === 'dark' ? 'dark' : 'light';
  document.documentElement.dataset.tema = t;
  $('s-tema').value = t;
}
async function intra() {
  arata('app');
  $('cont-nume').textContent = stare.cont; $('cont-initiala').textContent = (stare.cont || '?')[0].toUpperCase();
  $('b-cont').title = `${stare.cont} (${stare.gazda})`;
  $('s-furnizor').value = stare.setari.furnizor; $('plan-chatgpt').hidden = stare.setari.furnizor !== 'chatgpt';
  $('alerta-consum').hidden = true; $('consum').textContent = 'Se folosește planul ChatGPT';
  nou(); lista();
  const cheie = cheieModel();
  let gata = false;
  economic = null;
  try {
    const m = await api('modele');
    if (cheie !== cheieModel()) return;         // the subscription was changed meanwhile
    economic = m.find(x => x.recomandat) || null;
    // ChatGPT's „auto" is the account's strongest everyday model, not a choice per question: the light one is recommended.
    const implicit = economic ? 'Implicit (consum mai mare)' : 'Implicit (recomandat)';
    $('s-model').replaceChildren(new Option(implicit, 'auto'), ...m.map(x => new Option(x.recomandat ? x.nume + ' (recomandat, economic)' : x.nume, x.id)));
    gata = true;
  } catch {}
  $('s-model').value = stare.setari[cheie];
  if (!$('s-model').value) {
    const v = economic ? economic.id : 'auto';
    $('s-model').value = v; if (gata) stare.setari = await api('setari', {[cheie]: v});
  }
  deseneazaModel();
  consum();
}
const cheieModel = () => stare.setari.furnizor === 'chatgpt' ? 'model_chatgpt' : 'model';
// The list: all conversations, or with words in #i-cauta those whose title or messages contain them all (searched by the
// server, case and diacritics ignored; `fragment` shows the words in context).
let toate = [], cautareNr = 0;
async function lista() {
  const q = $('i-cauta').value.trim(), nr = ++cautareNr;
  let r; try { r = await api('conversatii', q ? {text: q} : {}); } catch { return; }
  if (nr !== cautareNr) return;         // a newer search started meanwhile
  toate = r; deseneazaLista();
}
function deseneazaLista() {
  const q = $('i-cauta').value.trim(), azi = new Date().setHours(0, 0, 0, 0) / 1000, copii = [];
  let grup = '';
  for (const c of toate) {
    const g = c.data >= azi ? 'Azi' : c.data >= azi - 86400 ? 'Ieri' : c.data >= azi - 7 * 86400 ? 'Ultimele 7 zile' : 'Mai vechi';
    if (g !== grup) copii.push(el('h3', '', grup = g));
    const r = el('div', 'conv' + (c.id === curent ? ' activ' : '')), b = el('button', '', c.titlu);
    if (c.fragment) { b.append(el('small', 'fragment', c.fragment)); r.classList.add('cu-fragment'); }
    b.title = c.fragment ? `${c.titlu}\n${c.fragment}` : c.titlu; b.onclick = () => deschide(c.id);
    const e = el('button', 'icon'), s = el('button', 'icon');
    e.title = e.ariaLabel = 'Redenumește'; e.append(svg('M4 20h4L19 9l-4-4L4 16z'));
    e.onclick = async () => { const t = await intreaba('Numele conversației', c.titlu); if (t) { await api('redenumire', {id: c.id, titlu: t}); lista(); } };
    s.title = s.ariaLabel = 'Șterge'; s.append(svg('M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13'));
    s.onclick = async () => { if (await intreaba(`Ștergeți conversația „${c.titlu}”?`)) { await api('stergere', {id: c.id}); if (c.id === curent) nou(); lista(); } };
    r.append(b, e, s); copii.push(r);
  }
  if (q && !copii.length) copii.push(el('p', 'gol', 'Nicio conversație nu conține aceste cuvinte.'));
  $('lista').replaceChildren(...copii);
}
{ let t; $('i-cauta').oninput = () => { clearTimeout(t); t = setTimeout(lista, 200); }; }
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
  else if (c.lucru) { m.append(el('div', 'pasi lucru', 'Se redactează răspunsul…')); urmareste(id); }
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
  const d = el('div', 'msg'), c = el('div', 'text'); d.raspuns = t; randeaza(t, c, true); d.append(c, unelte(t)); $('mesaje').append(d);
  surse(t, d, false); return d;
}
function unelte(t) {
  const u = el('div', 'unelte'), b = el('button', '', 'Copiază');
  b.onclick = async () => { await copiaza(t.replace(/!\[([^\]]*)\]\([^)]*\)\n*/g, '')); b.textContent = 'Copiat'; setTimeout(() => b.textContent = 'Copiază', 1500); };
  u.append(b); return u;
}
function reia(text, cutie, cuJurnal) {
  const u = el('div', 'unelte'), b = el('button', '', 'Încearcă din nou');
  if (cuJurnal) { const j = el('button', '', 'Salvează Log-ul'); j.title = 'Pentru debug'; j.onclick = salveazaJurnal; u.append(j); }
  const tinta = cutie || el('div', 'msg');
  b.onclick = () => { if (ruleaza) return; tinta.remove(); trimite(text, true); };
  u.prepend(b); tinta.append(u);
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
  const box = el('div', 'msg'), pasi = el('div', 'pasi lucru', 'Se analizează întrebarea…'), corp = el('div', 'text');
  box.append(pasi, corp); $('mesaje').append(box); jos(true);
  const r = ruleaza = {id: curent, box};
  butoane();
  let txt = '', cadru = 0, gata = false;
  const deseneaza = () => {
    cadru = 0; const f = laFinal(); randeaza(txt, corp, true);
    if (box.isConnected) jos(f);
  };
  const ev = e => {
    if (e.t === 'id') { const nou = curent === r.id; r.id = e.id; if (nou) curent = e.id; lista(); butoane(); }
    else if (e.t === 'pas') { const f = laFinal(); pasi.textContent = e.v; jos(f); }
    else if (e.t === 'sterge') txt = '';
    else if (e.t === 'delta') { txt += e.v; if (txt.trim()) pasi.textContent = 'Se redactează răspunsul…'; }
    else if (e.t === 'gata') { gata = true; txt = e.v || txt; pasi.remove(); deseneaza(); if (txt) { box.raspuns = txt; box.append(unelte(txt)); surse(txt, box, !e.oprit && r.id === curent); } if (e.oprit) box.append(el('div', 'pasi', 'Răspunsul a fost oprit.')); if (!txt) reia(text, box); }
    else if (e.t === 'eroare') { gata = true; pasi.remove(); corp.replaceChildren(); const d = el('div', 'error'); eroare(d, e.v, e.detalii); box.append(d); reia(text, box, true); }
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
  ruleaza = null; butoane(); lista(); consum(true);
  if (box.isConnected) jos(laFinal());
}

/* ---- the ChatGPT plan's usage: a meter under the question box, an alert at 50, 75, 90 % and at the limit ---- */
let economic = null;            // the account's light model, offered when the plan runs low
const PRAGURI = [90, 75, 50];
const NUME_FER = {'5h': 'limita de 5 ore', saptamana: 'limita săptămânală'};
const cand = s => new Date(s * 1000).toLocaleString('ro-RO', {weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit'});
async function consum(nou) {
  if (stare.setari.furnizor !== 'chatgpt') return;
  let c; try { c = await api('consum', {nou: !!nou}); } catch { return; }
  if (stare.setari.furnizor !== 'chatgpt' || !c.ferestre || !c.ferestre.length) return;
  deseneazaConsum(c); alerteaza(c);
}
function deseneazaConsum(c) {
  const parti = c.ferestre.map(f => {
    const s = el('span', 'fer ' + (f.procent >= 90 ? 'critic' : f.procent >= 75 ? 'atentie' : '')), b = el('span', 'bara'), i = el('i');
    i.style.width = f.procent + '%'; b.append(i);
    s.append(el('span', '', f.fel === '5h' ? '5 ore' : f.fel === 'saptamana' ? 'săptămână' : f.fel), b, el('b', '', f.procent + '%'));
    s.title = `${NUME_FER[f.fel] || f.fel}: ${f.procent}% folosit, se reînnoiește ${cand(f.resetare)}`;
    return s;
  });
  $('consum').replaceChildren('Plan ChatGPT:', ...parti);
  $('consum').title = 'Cât s-a folosit din limitele Codex ale planului ChatGPT. Sunt comune cu orice altă folosire a Codex pe acest cont.';
}
function alerteaza(c) {
  let tinta = null;
  for (const f of c.ferestre) {
    const prag = c.blocat && f.procent >= 100 ? 100 : PRAGURI.find(x => f.procent >= x);
    if (prag && (!tinta || prag > tinta.prag)) tinta = {f, prag};
  }
  if (c.blocat && !tinta) tinta = {f: c.ferestre[0], prag: 100};
  const a = $('alerta-consum');
  if (!tinta) return (a.hidden = true);
  const cheie = `${tinta.f.fel}-${tinta.f.resetare}-${tinta.prag}`;
  if ((stare.setari.consum_vazut || []).includes(cheie)) return;
  const peEconomic = economic && stare.setari.model_chatgpt === economic.id;
  let t = tinta.prag === 100
    ? `Limita planului ChatGPT a fost atinsă. Asistentul poate răspunde din nou ${cand(tinta.f.resetare)}.`
    : `Ați folosit ${tinta.f.procent}% din ${NUME_FER[tinta.f.fel] || 'limita'} a planului ChatGPT; se reînnoiește ${cand(tinta.f.resetare)}.`;
  if (economic && !peEconomic) t += ` Modelul ${economic.nume} răspunde bine la întrebările din curs și consumă de multe ori mai puțin.`;
  else if (peEconomic && tinta.prag < 100) t += ' Folosiți deja modelul cel mai economic.';
  a.querySelector('p').textContent = t;
  a.className = tinta.prag >= 90 ? 'critic' : '';
  $('b-economic').hidden = !economic || peEconomic;
  if (economic) $('b-economic').textContent = 'Treceți la ' + economic.nume;
  a.dataset.cheie = cheie; a.hidden = false;
}
async function vazut() {        // kept in the settings: the page's storage is lost at each start (the port changes)
  $('alerta-consum').hidden = true;
  stare.setari = await api('setari', {consum_vazut: [...(stare.setari.consum_vazut || []), $('alerta-consum').dataset.cheie].slice(-8)});
}
$('b-alerta-inchide').onclick = vazut;
$('b-economic').onclick = async () => {
  stare.setari = await api('setari', {model_chatgpt: economic.id});
  if (cheieModel() === 'model_chatgpt') { $('s-model').value = economic.id; deseneazaModel(); }
  await vazut();
};
setInterval(() => { if (!$('app').hidden && !document.hidden) consum(); }, 5 * 60 * 1000);

/* ---- Chestionar ---- */
let quiz = null, sursa = 'oficiale';
const alegeri = {}, deschise = new Set();       // question key -> chosen option; open categories
const norm = t => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
let dinCurs = false;       // the question was started from the course reader: offer the way back
function vedere(v) {
  if (v !== 'cursuri') { retinePozitia(); ascundePop(); }
  if (v !== 'chat') dinCurs = false;
  $('b-inapoi-curs').hidden = !(v === 'chat' && dinCurs);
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
  const b = el('button', 'q-intreaba'); b.append(svg('M5 5h14v10H10l-5 4z'), 'Cere explicația asistentului');
  d.dataset.q = cheie; d.intreaba = b.onclick = () => intreabaAsistentul(textIntrebare(q), true, 'chestionar');
  d.append(b);
  return d;
}
// The question as the user would type it; says whether it is official (rule of the project).
function textIntrebare(q) {
  const s = quiz.find(x => x.id === sursa), fel = sursa === 'oficiale' ? 'chestionarul oficial al Aeroclubului României' : `chestionarul neoficial „${s.nume}”`;
  return `Explică-mi întrebarea ${q.nr.replace(/^N/, '')} din ${fel} și de ce acesta este răspunsul corect:\n\n${q.text}\n`
    + q.variante.map((x, i) => `${'abcde'[i]}) ${x}`).join('\n') + `\n\nRăspuns indicat: ${'abcde'[q.corect]})`;
}
$('q-cauta').oninput = deseneazaChestionar;
$('q-arata').onchange = deseneazaChestionar;
$('q-reia').onclick = () => { for (const k in alegeri) delete alegeri[k]; deseneazaChestionar(); };

/* ---- input ---- */
const camp = $('i-text');
// Puts a question about something on screen into a conversation: sent at once, or left in the box to be completed.
// From Cursuri (de = 'curs') or Chestionar (de = 'chestionar') it always opens a new conversation, never a follow-up.
function intreabaAsistentul(text, acum, de) {
  if (de) nou(); else { $('panou').hidden = true; vedere('chat'); }
  if (de === 'curs') { dinCurs = true; $('b-inapoi-curs').hidden = false; }
  if (acum && !ruleaza && !camp.value.trim()) return trimite(text);
  camp.value = text + (camp.value.trim() ? '\n\n' + camp.value : acum || text.endsWith(' ') ? '' : '\n\n');
  inaltime(); camp.focus(); camp.setSelectionRange(camp.value.length, camp.value.length); camp.scrollTop = camp.scrollHeight;
}
const scurt = t => t.length > 1500 ? t.slice(0, 1500) + '…' : t;
$('b-inapoi-curs').onclick = () => $('b-cursuri').click();

/* ---- right-click menu: what can be done with the thing under the mouse, without copying it by hand ---- */
function meniuCtx(e) {
  if (e.target.closest('input, textarea, select, dialog')) return null;          // Windows' own menu: paste, undo
  const tinta = e.target.nodeType === 1 ? e.target : e.target.parentElement, m = [];
  const ales = getSelection().toString().replace(/\s+/g, ' ').trim();
  const x = pagina && $('c-text').contains(tinta) ? dinSelectie() : null;          // a selection in the course reader
  const q = tinta.closest('.q'), msg = tinta.closest('#mesaje .msg'), conv = tinta.closest('.conv');
  if (x) {
    m.push(['Întreabă asistentul despre textul ales', () => intreabaDespre(x)], ['Explică-mi textul ales', () => intreabaDespre(x, true)], null,
      ['Evidențiază', () => { getSelection().removeAllRanges(); puneInsemnare({...x, culoare: 'galben'}); }],
      ['Adaugă o notă', () => { getSelection().removeAllRanges(); noteaza(x); }], ['Copiază', () => copiaza(x.text)]);
  } else if (ales && tinta.closest('#mesaje, #panou-text, #q-lista, #c-text')) {
    const unde = tinta.closest('#panou-text') && panouAdresa ? ` (${panouAdresa})` : '';
    const de = tinta.closest('#q-lista') ? 'chestionar' : tinta.closest('#c-text') ? 'curs' : undefined;
    m.push(['Întreabă asistentul despre textul ales', () => intreabaAsistentul(`„${scurt(ales)}”${unde}`, false, de)],
      ['Explică-mi textul ales', () => intreabaAsistentul(`Explică-mi pe înțeles: „${scurt(ales)}”${unde}`, true, de)], null, ['Copiază', () => copiaza(ales)]);
  } else if (q) m.push(['Cere explicația asistentului', q.intreaba], ['Copiază întrebarea', () => copiaza(q.querySelector('.q-text').textContent)]);
  else if (pagina && tinta.closest('#c-foaie')) {
    const s = cititor.semne.includes(pagina.adresa);
    m.push(['Întreabă asistentul despre această pagină', () => $('c-intreaba').click()], [s ? 'Scoate semnul de carte' : 'Pune semn de carte', () => $('c-semn').click()],
      ['Caută în acest curs', () => { lateral(true); fila('cautare'); $('c-cauta').select(); }]);
  } else if (tinta.closest('#panou-text') && panouAdresa && !panouAdresa.startsWith('chest/'))
    m.push(['Întreabă asistentul despre această pagină', () => intreabaAsistentul(`Despre pagina ${panouAdresa}: `)], ['Deschide în Cursuri', () => $('b-citeste').click()]);
  else if (msg && msg.querySelector('.text')) {
    const b = [...msg.querySelectorAll('.unelte button')];
    if (msg.classList.contains('user')) m.push(['Copiază întrebarea', () => copiaza(msg.textContent)], ['Pune din nou această întrebare', () => intreabaAsistentul(msg.textContent)]);
    else if (b.length) m.push(['Copiază răspunsul', () => b[0].click()]);
  } else if (conv) m.push(['Deschide', () => conv.children[0].click()], ['Redenumește', () => conv.children[1].click()], ['Șterge', () => conv.children[2].click()]);
  return m;
}
function inchideCtx() { $('ctx').hidden = true; }
document.addEventListener('contextmenu', e => {
  const m = meniuCtx(e);
  if (!m) return inchideCtx();
  e.preventDefault(); ascundePop();
  if (!m.length) return inchideCtx();
  const c = $('ctx');
  c.replaceChildren(...m.map(x => { if (!x) return el('hr'); const b = el('button', '', x[0]); b.setAttribute('role', 'menuitem'); b.onclick = () => { inchideCtx(); x[1](); }; return b; }));
  c.hidden = false;
  c.style.left = Math.max(6, Math.min(e.clientX, innerWidth - c.offsetWidth - 6)) + 'px';
  c.style.top = Math.max(6, Math.min(e.clientY, innerHeight - c.offsetHeight - 6)) + 'px';
});
$('ctx').onmousedown = e => e.preventDefault();          // keeps the selection the menu is about
document.addEventListener('mousedown', e => { if (!$('ctx').contains(e.target)) inchideCtx(); });
document.addEventListener('scroll', inchideCtx, true);
addEventListener('blur', inchideCtx); addEventListener('resize', inchideCtx);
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
document.addEventListener('keydown', e => { if (e.key === 'Escape') { $('meniu').hidden = $('meniu-model').hidden = true; inchideCtx(); if (!document.querySelector('dialog[open]')) $('panou').hidden = true; } });
// The model is chosen in the question box, as in ChatGPT: #b-model shows it, #meniu-model lists the account's models.
// #s-model (hidden) keeps the list and the choice.
const numeModel = o => o ? o.text.replace(/\s*\(.*\)$/, '') : '';
const notaModel = o => (/\((.*)\)$/.exec(o.text) || [])[1] || '';
function deseneazaModel() {
  const o = $('s-model').selectedOptions[0];
  $('model-nume').textContent = numeModel(o);
  $('b-model').title = `Modelul care răspunde: ${o ? o.text : ''}. Apăsați pentru a-l schimba.`;
}
async function alegeModel(v) {
  $('meniu-model').hidden = true; $('b-model').setAttribute('aria-expanded', false);
  if (v === $('s-model').value) return;
  $('s-model').value = v; deseneazaModel();
  stare.setari = await api('setari', {[cheieModel()]: v});
}
$('b-model').onclick = e => {
  e.stopPropagation();
  const m = $('meniu-model');
  if (!m.hidden) { m.hidden = true; $('b-model').setAttribute('aria-expanded', false); return; }
  const ales = $('s-model').value;
  m.replaceChildren(el('div', 'mm-titlu', 'Model'), ...[...$('s-model').options].map(o => {
    const b = el('button', o.value === ales ? 'activ' : ''); b.type = 'button'; b.setAttribute('role', 'menuitemradio');
    b.setAttribute('aria-checked', o.value === ales); b.dataset.model = o.value;
    const t = el('span', 'mm-text'); t.append(el('b', '', numeModel(o)));
    if (notaModel(o)) t.append(el('small', '', notaModel(o)));
    b.append(t, svg('M5 12l5 5 9-10')); b.onclick = () => alegeModel(o.value);
    return b;
  }));
  m.hidden = false; $('b-model').setAttribute('aria-expanded', true);
  (m.querySelector('.activ') || m.querySelector('button')).focus();
};
document.addEventListener('click', e => { if (!$('meniu-model').contains(e.target)) { $('meniu-model').hidden = true; $('b-model').setAttribute('aria-expanded', false); } });
$('s-model').onchange = async e => { deseneazaModel(); stare.setari = await api('setari', {[cheieModel()]: e.target.value}); };
$('s-furnizor').onchange = e => schimba(e.target.value);
$('s-tema').onchange = async e => { stare.setari = await api('setari', {tema: e.target.value}); tema(stare.setari.tema); };
$('b-deconectare').onclick = async () => {
  if (!await intreaba(`Vă deconectați de la ${NUME[stare.setari.furnizor].replace(' Copilot', '')}? Conversațiile rămân pe acest calculator.`)) return;
  try { await api('deconectare'); } catch (e) { return intreaba('Deconectarea nu a reușit: ' + e.message); }
  $('splash-text').textContent = 'Se pornește…'; arata('splash'); porneste();
};
porneste();
