"""The interface in a real browser engine (Edge, the same engine as the app window). Any script error fails the test."""
import os
import re

import pytest
from playwright.sync_api import expect, sync_playwright

from conftest import APP

SHOTS = os.path.join(APP, 'build', 'capturi')


@pytest.fixture(scope='module')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(channel='msedge')
        yield b
        b.close()


@pytest.fixture
def page(server, browser):
    server.signed_in = True
    ctx = browser.new_context(viewport={'width': 1240, 'height': 820}, color_scheme='light')
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'fig/ffffffff' not in m.location.get('url', '') else None)
    pg.goto(server.url)
    expect(pg.locator('#app')).to_be_visible(timeout=20000)
    yield pg
    ctx.close()
    # Hostile HTML in an answer: the content policy reports what it blocked (the tests check that nothing ran).
    assert [e for e in errors if 'inline event handler' not in e] == []


def ask(page, text):
    page.locator('#i-text').fill(text)
    page.keyboard.press('Enter')


def answered(page):
    expect(page.locator('#b-opreste')).to_be_hidden(timeout=20000)


def shot(page, name):
    os.makedirs(SHOTS, exist_ok=True)
    page.screenshot(path=os.path.join(SHOTS, name + '.png'))


def no_sideways_scroll(page):
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.evaluate("[...document.querySelectorAll('#flux, #chestionar, #panou-text, #lista, #c-raft, #c-foaie, .c-fila')].every(e => e.scrollWidth <= e.clientWidth + 1)")


# ---- name, empty screen ----
def test_name(page):
    assert page.title() == 'Asistent Aeroclubul României'
    assert 'PPL' not in page.content()


def test_no_suggested_questions(page):
    expect(page.locator('#sugestii')).to_have_count(0)
    assert page.locator('#gol button').count() == 0
    shot(page, 'gol')


def test_focus_and_send_button(page):
    expect(page.locator('#i-text')).to_be_focused()
    expect(page.locator('#b-trimite')).to_be_disabled()
    page.keyboard.type('   ')
    expect(page.locator('#b-trimite')).to_be_disabled()
    page.keyboard.press('Enter')
    assert page.locator('.msg').count() == 0
    page.keyboard.type('a')
    expect(page.locator('#b-trimite')).to_be_enabled()


# ---- chat ----
def test_answer(page):
    ask(page, 'Ce este QNH?')
    expect(page.locator('.msg.user')).to_have_text('Ce este QNH?')
    expect(page.locator('#b-opreste')).to_be_visible()
    answered(page)
    a = page.locator('.msg:not(.user)')
    expect(a.locator('strong')).to_have_text('QNH')
    assert a.locator('.katex').count() == 1 and '5$ sau 10$' in a.inner_text()
    assert a.locator('.sursa').all_inner_texts() == ['Meteorologie · 10/02', 'Cunoașterea aeronavei · 09/05']
    assert 'Caut mai întâi' not in a.inner_text() and page.locator('.pasi').count() == 0
    expect(page.locator('.conv.activ')).to_contain_text('Ce este QNH?')
    expect(page.locator('#i-text')).to_have_value('')
    no_sideways_scroll(page)
    shot(page, 'raspuns')


def test_shift_enter_and_height(page):
    h = page.locator('#i-text').bounding_box()['height']
    page.locator('#i-text').fill('unu')
    for _ in range(30):
        page.keyboard.press('Shift+Enter')
    assert h < page.locator('#i-text').bounding_box()['height'] <= 221
    page.keyboard.type('doi')
    page.keyboard.press('Enter')
    answered(page)
    assert page.locator('#i-text').bounding_box()['height'] == h


def test_user_text_is_not_markup(page):
    ask(page, '<b>x</b> **y** <img src=x onerror=alert(1)>')
    expect(page.locator('.msg.user')).to_have_text('<b>x</b> **y** <img src=x onerror=alert(1)>')
    answered(page)


def test_answer_cannot_run_code(page):
    ask(page, 'XSS')
    answered(page)
    assert page.evaluate('window.spart') is None
    assert page.locator('.msg img').count() == 0 and page.locator('.msg script').count() == 0 and page.locator('.msg a').count() == 0


def test_source_panel(page):
    ask(page, 'q')
    answered(page)
    page.locator('.sursa').first.click()
    expect(page.locator('#panou')).to_be_visible()
    expect(page.locator('#panou-titlu')).not_to_be_empty()
    assert 'QNH' in page.locator('#panou-text').inner_text()
    no_sideways_scroll(page)
    shot(page, 'pagina')
    page.keyboard.press('Escape')
    expect(page.locator('#panou')).to_be_hidden()
    page.locator('.sursa').first.click()
    page.locator('#b-panou').click()
    expect(page.locator('#panou')).to_be_hidden()


def test_figures_named_by_file(page):
    ask(page, 'FIGURA')
    answered(page)
    figs = page.locator('.msg .text figure img')
    expect(figs).to_have_count(4)       # the missing one is removed
    for i in range(4):
        figs.nth(i).scroll_into_view_if_needed()
        expect(figs.nth(i)).to_have_js_property('complete', True)
        assert figs.nth(i).evaluate('e => e.naturalWidth') > 20
    assert '_img.jpg' not in page.locator('.msg .text').inner_text()
    figs.first.click()
    expect(page.locator('#lupa')).to_be_visible()
    shot(page, 'figura')
    page.locator('#lupa').click()
    expect(page.locator('#lupa')).to_be_hidden()


def test_figures_of_cited_pages(page):
    ask(page, 'FIGURA')
    answered(page)
    d = page.locator('.figuri')
    expect(d).to_be_visible()
    assert d.locator('img').count() == 0
    d.locator('summary').click()
    expect(d.locator('img').first).to_be_visible()
    assert 1 <= d.locator('img').count() <= 6


def test_stop(page):
    ask(page, 'LENT')
    expect(page.locator('.msg .text')).to_contain_text('rând lung', timeout=15000)
    page.locator('#b-opreste').click()
    expect(page.locator('#b-trimite')).to_be_visible(timeout=10000)
    expect(page.locator('.msg').last).to_contain_text('Răspuns oprit.')
    ask(page, 'după oprire')
    expect(page.locator('.msg').last).to_contain_text('Ai întrebat: după oprire', timeout=15000)


@pytest.mark.parametrize('q,part', [('EROARE', 'Modelul ales'), ('FARACONT', 'expirat'), ('CADE', 'eroare')])
def test_error_and_retry(page, q, part):
    ask(page, q)
    expect(page.locator('.msg .error')).to_contain_text(part, timeout=15000)
    assert page.locator('.msg.user').count() == 1
    page.get_by_role('button', name='Încearcă din nou').click()
    expect(page.locator('#b-opreste')).to_be_visible()
    answered(page)
    expect(page.locator('.msg .error')).to_have_count(1)
    assert page.locator('.msg.user').count() == 1


def test_copy(page):
    ask(page, 'copiere')
    answered(page)
    page.locator('.unelte button', has_text='Copiază').click()
    expect(page.locator('.unelte button')).to_have_text('Copiat')
    assert 'Ai întrebat: copiere' in page.evaluate('navigator.clipboard.readText()')


def test_cannot_send_twice(page):
    ask(page, 'LENT')
    page.locator('#i-text').fill('a doua')
    page.keyboard.press('Enter')
    assert page.locator('.msg.user').count() == 1
    expect(page.locator('#i-text')).to_have_value('a doua')
    page.locator('#b-opreste').click()
    answered(page)


def test_switch_conversation_while_answering(page):
    ask(page, 'LENT unu')
    expect(page.locator('.conv.activ')).to_contain_text('LENT unu')
    page.locator('#b-nou').click()
    expect(page.locator('#gol')).to_be_visible()
    assert page.locator('.msg').count() == 0
    expect(page.locator('#b-opreste')).to_be_hidden()
    page.locator('.conv button', has_text='LENT unu').first.click()
    expect(page.locator('.msg.user')).to_have_count(1)
    expect(page.locator('#b-opreste')).to_be_visible()
    page.locator('#b-opreste').click()
    answered(page)
    expect(page.locator('.msg')).to_have_count(2)


def test_reload_while_answering(page):
    ask(page, 'LENT reincarcat')
    expect(page.locator('.conv.activ')).to_contain_text('reincarcat')
    page.reload()
    page.locator('.conv button', has_text='reincarcat').first.click()
    expect(page.locator('.pasi')).to_be_visible()
    page.wait_for_timeout(3000)      # let some text be written
    cid = page.evaluate('curent')
    page.evaluate("id => api('opreste', {id})", cid)
    expect(page.locator('.msg:not(.user)')).to_contain_text('rând', timeout=15000)
    expect(page.locator('.pasi')).to_have_count(0)


def test_scrolling(page):
    ask(page, 'LUNG')
    answered(page)
    expect(page.locator('.sursa')).to_be_in_viewport()
    expect(page.locator('#b-jos')).to_be_hidden()
    page.locator('#flux').evaluate('e => e.scrollTop = 0')
    expect(page.locator('#b-jos')).to_be_visible()
    page.locator('#b-jos').click()
    expect(page.locator('.sursa')).to_be_in_viewport()


def test_huge_words_and_tables_fit(page):
    ask(page, 'URIAS ' + 'w' * 500)
    answered(page)
    no_sideways_scroll(page)


# ---- conversations ----
def test_conversations(page):
    ask(page, 'conversația mea ăî')
    answered(page)
    row = page.locator('.conv', has_text='conversația mea ăî').first
    row.hover()
    row.get_by_title('Redenumește').click()
    page.locator('#intreaba input').fill('Titlu schimbat <b>')
    page.keyboard.press('Enter')
    row = page.locator('.conv', has_text='Titlu schimbat <b>')
    expect(row).to_have_count(1)
    page.locator('#i-cauta').fill('schimbat')
    expect(page.locator('.conv')).to_have_count(1)
    page.locator('#i-cauta').fill('')
    row.hover()
    row.get_by_title('Șterge').click()
    page.keyboard.press('Escape')
    expect(row).to_have_count(1)
    row.hover()
    row.get_by_title('Șterge').click()
    page.locator('#intreaba .primary').click()
    expect(row).to_have_count(0)
    expect(page.locator('#gol')).to_be_visible()


def test_reopened_conversation_looks_the_same(page):
    ask(page, 'Identic?')
    answered(page)
    before = page.locator('.msg .text').inner_html()
    page.reload()
    page.locator('.conv button', has_text='Identic?').first.click()
    expect(page.locator('.msg .text')).to_have_count(1)
    assert page.locator('.msg .text').inner_html() == before


# ---- account, settings ----
def test_menu_theme_model(page):
    page.locator('#b-cont').click()
    expect(page.locator('#meniu')).to_be_visible()
    assert page.locator('#s-model option').all_inner_texts() == ['Implicit (recomandat)', 'Model A']
    page.locator('#s-tema').select_option('dark')
    expect(page.locator('html')).to_have_attribute('data-tema', 'dark')
    shot(page, 'intunecat')
    page.reload()
    expect(page.locator('html')).to_have_attribute('data-tema', 'dark')
    page.locator('#b-cont').click()
    page.locator('#s-tema').select_option('auto')
    expect(page.locator('html')).to_have_attribute('data-tema', 'light')
    page.locator('main').click()
    expect(page.locator('#meniu')).to_be_hidden()


def test_sign_out_and_sign_in_screen(page, server):
    page.locator('#b-cont').click()
    page.locator('#b-deconectare').click()
    page.locator('#intreaba .primary').click()
    expect(page.locator('#conectare')).to_be_visible(timeout=10000)
    expect(page.locator('#app')).to_be_hidden()
    shot(page, 'conectare')
    page.locator('#c-ghe').check()
    page.locator('#b-conectare').click()
    expect(page.locator('#eroare-conectare')).to_contain_text('adresa GitHub')
    page.locator('#i-gazda').fill('gresit.com')
    page.locator('#b-conectare').click()
    expect(page.locator('#eroare-conectare')).to_contain_text('firma.ghe.com')
    server.signed_in = True
    page.reload()
    expect(page.locator('#app')).to_be_visible()


def test_sidebar(page):
    page.locator('#b-ascunde').click()
    expect(page.locator('#bara')).to_be_hidden()
    page.locator('#b-arata').click()
    expect(page.locator('#bara')).to_be_visible()


# ---- Chestionar ----
@pytest.fixture
def quiz(page):
    page.get_by_role('button', name='Chestionar').click()
    expect(page.locator('.q-cat').first).to_be_visible()
    return page


def test_quiz_sources_and_categories(quiz):
    assert quiz.locator('#q-surse button').all_inner_texts() == ['Oficiale din 2021 (170)', 'Teste de la Aerodrom Barza (297)']
    assert quiz.locator('.q-cat summary small').all_inner_texts() == [
        '25 de întrebări', '34 de întrebări', '15 întrebări', '20 de întrebări', '15 întrebări', '5 întrebări', '25 de întrebări',
        '20 de întrebări', '11 întrebări']
    expect(quiz.locator('#chat')).to_be_hidden()
    expect(quiz.locator('#q-nota')).to_contain_text('oficiale')
    shot(quiz, 'chestionar')
    quiz.get_by_role('tab', name='Teste de la Aerodrom Barza').click()
    expect(quiz.locator('#q-nota')).to_contain_text('neoficiale')
    assert quiz.locator('.q-cat summary span').all_inner_texts() == [
        'Legislație aeronautică', 'Cunoașterea aeronavei', 'Performanțe de zbor și planificare', 'Performanțe umane', 'Meteorologie',
        'Navigație', 'Proceduri operaționale', 'Principiile zborului', 'Comunicații']


@pytest.mark.parametrize('tab,total', [('Oficiale din 2021', 170), ('Teste de la Aerodrom Barza', 297)])
def test_quiz_shows_every_question(quiz, server, tab, total):
    quiz.get_by_role('tab', name=tab).click()
    cats = quiz.locator('.q-cat')
    for i in range(cats.count()):
        cats.nth(i).locator('summary').click()
    expect(quiz.locator('.q')).to_have_count(total)
    expect(quiz.locator('.q-v')).to_have_count(total * 4)
    data = next(s for s in server.k.quiz if s['nume'] == tab)
    texts = quiz.locator('.q-text').all_text_contents()
    want = [re.sub('^N', '', q['nr']) + q['text'] for c in data['categorii'] for q in c['intrebari']]
    assert texts == want
    assert quiz.locator('.q-v.bun').count() == 0        # answers hidden until asked
    no_sideways_scroll(quiz)
    quiz.locator('#q-arata').check()
    expect(quiz.locator('.q-v.bun')).to_have_count(total)
    shown = quiz.locator('.q-v.bun span').all_text_contents()
    assert shown == [q['variante'][q['corect']] for c in data['categorii'] for q in c['intrebari']]
    quiz.locator('#q-arata').uncheck()
    expect(quiz.locator('.q-v.bun')).to_have_count(0)


def test_quiz_choose(quiz, server):
    quiz.locator('.q-cat summary').nth(4).click()
    q = server.k.quiz[0]['categorii'][4]['intrebari'][0]
    card = quiz.locator('.q').first
    card.locator('.q-v').nth((q['corect'] + 1) % 4).click()
    expect(card.locator('.q-v.rau')).to_contain_text('Greșit')
    expect(card.locator('.q-v.bun')).to_contain_text(q['variante'][q['corect']])
    second = quiz.locator('.q').nth(1)
    second.locator('.q-v').nth(server.k.quiz[0]['categorii'][4]['intrebari'][1]['corect']).click()
    expect(second.locator('.q-v.bun')).to_contain_text('✓ Corect')
    assert second.locator('.q-v.rau').count() == 0
    shot(quiz, 'chestionar-raspuns')
    quiz.get_by_role('tab', name='Barza').click()
    assert quiz.locator('.q-v.bun').count() == 0
    quiz.get_by_role('tab', name='Oficiale').click()        # choices and open category are kept
    expect(quiz.locator('.q-v.bun')).to_have_count(2)
    quiz.locator('#q-reia').click()
    expect(quiz.locator('.q-v.bun')).to_have_count(0)
    expect(quiz.locator('.q')).to_have_count(15)


def test_quiz_category_closes(quiz):
    s = quiz.locator('.q-cat summary').first
    s.click()
    expect(quiz.locator('.q').first).to_be_visible()
    s.click()
    expect(quiz.locator('.q').first).to_be_hidden()
    s.focus()
    quiz.keyboard.press('Enter')
    expect(quiz.locator('.q').first).to_be_visible()


def test_quiz_search(quiz):
    quiz.locator('#q-cauta').fill('PLANSEU decolare xyzq')
    expect(quiz.locator('.q-gol')).to_have_text('Nicio întrebare găsită.')
    quiz.locator('#q-cauta').fill('atmosfera')
    n = quiz.locator('.q').count()
    quiz.locator('#q-cauta').fill('Atmosferă')
    assert quiz.locator('.q').count() == n > 1
    quiz.locator('#q-cauta').fill('.*(')
    expect(quiz.locator('.q-gol')).to_be_visible()
    quiz.locator('#q-cauta').fill('')
    expect(quiz.locator('.q-cat')).to_have_count(9)
    expect(quiz.locator('.q-cat[open]')).to_have_count(0)


def test_quiz_flagged_key(quiz):
    quiz.get_by_role('tab', name='Barza').click()
    quiz.locator('#q-cauta').fill('abrevierea aeronautică CTR')
    card = quiz.locator('.q', has_text='CTR')
    assert 'Atenție' not in card.inner_text()
    card.locator('.q-v').first.click()
    expect(card).to_contain_text('Atenție: cheia site-ului pare greșită')


def test_quiz_and_chat_together(quiz):
    quiz.locator('#b-nou').click()
    expect(quiz.locator('#chestionar')).to_be_hidden()
    ask(quiz, 'LENT chestionar')
    expect(quiz.locator('.conv.activ')).to_contain_text('LENT chestionar')
    quiz.get_by_role('button', name='Chestionar', exact=True).click()
    expect(quiz.locator('#chestionar')).to_be_visible()
    expect(quiz.locator('#chat')).to_be_hidden()
    quiz.locator('.conv button', has_text='LENT chestionar').first.click()
    expect(quiz.locator('#chat')).to_be_visible()
    quiz.locator('#b-opreste').click()
    answered(quiz)
    expect(quiz.locator('.msg')).to_have_count(2)


# ---- courses ----
@pytest.fixture
def course(page, server):
    if os.path.exists(server.library.path):
        os.remove(server.library.path)
    page.locator('#b-cursuri').click()
    page.locator('.c-carte[data-curs=met]').click()
    expect(page.locator('#c-text')).not_to_be_empty()
    page.locator('#c-cuprins summary', has_text='10. Altimetrie').click()
    page.locator('[data-adresa="met/10/02"]').click()
    expect(page.locator('#c-text')).to_contain_text('QNH')
    expect(page.locator('#c-text img').first).to_have_js_property('complete', True)
    return page


def reopen(page):
    page.wait_for_timeout(900)
    page.reload()
    expect(page.locator('#app')).to_be_visible(timeout=20000)
    page.locator('#b-cursuri').click()
    expect(page.locator('#c-text')).to_contain_text('QNH')
    page.wait_for_timeout(400)


def select_text(page, words):
    page.locator('#c-text p', has_text=words).first.scroll_into_view_if_needed()
    page.evaluate("""words => {
      const w = document.createTreeWalker(document.getElementById('c-text'), NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const i = w.currentNode.nodeValue.indexOf(words); if (i >= 0) { const r = new Range();
        r.setStart(w.currentNode, i); r.setEnd(w.currentNode, i + words.length); getSelection().removeAllRanges(); getSelection().addRange(r);
        w.currentNode.parentElement.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
        w.currentNode.parentElement.dispatchEvent(new MouseEvent('mouseup', {bubbles: true})); return; } } }""", words)
    expect(page.locator('#c-pop')).to_be_visible()


def test_courses_tab_is_above_the_quiz(page):
    assert page.locator('#b-cursuri').bounding_box()['y'] < page.locator('#b-chestionar').bounding_box()['y']
    page.locator('#b-cursuri').click()
    assert page.locator('#chat').is_hidden()


def test_course_reopens_where_it_was_left(course):
    course.locator('#c-foaie').evaluate('e => e.scrollTop = 900')
    place = course.locator('#c-foaie').evaluate('e => e.scrollTop')
    assert place > 300
    shot(course, 'curs')
    course.locator('#b-chestionar').click()
    course.locator('#b-cursuri').click()
    assert abs(course.locator('#c-foaie').evaluate('e => e.scrollTop') - place) < 30
    reopen(course)
    assert abs(course.locator('#c-foaie').evaluate('e => e.scrollTop') - place) < 30


def test_course_highlight_and_note(course):
    words = 'calajul altimetrului'
    select_text(course, words)
    course.locator('#c-pop .c-culoare.verde').click()
    mark = course.locator('mark.insemnat')
    expect(mark.first).to_have_text(words)
    mark.first.click()
    course.locator('#c-pop button', has_text='Notă').click()
    course.locator('#c-nota textarea').fill('de reținut')
    course.locator('#c-nota .primary').click()
    expect(course.locator('mark.cu-nota')).to_have_count(1)
    reopen(course)
    expect(course.locator('mark.verde.cu-nota')).to_have_text(words)
    course.locator('#c-file [data-fila=insemnari]').click()
    expect(course.locator('#c-insemnari')).to_contain_text('de reținut')
    shot(course, 'curs-insemnari')
    course.locator('mark.insemnat').click()
    course.locator('#c-pop button', has_text='Șterge').click()
    expect(course.locator('mark.insemnat')).to_have_count(0)


def test_course_select_with_the_mouse_over_paragraphs(course):
    p = course.locator('#c-text p')
    p.nth(1).scroll_into_view_if_needed()
    a, b = p.nth(0).bounding_box(), p.nth(1).bounding_box()
    course.mouse.move(a['x'] + 60, a['y'] + 12)
    course.mouse.down()
    course.mouse.move(b['x'] + 200, b['y'] + 12, steps=8)
    course.mouse.up()
    expect(course.locator('#c-pop')).to_be_visible()
    shot(course, 'curs-selectie')
    before = course.locator('#c-text').inner_text()
    course.locator('#c-pop .c-culoare.roz').click()
    expect(course.locator('#c-pop')).to_be_hidden()
    expect(course.locator('mark.roz')).to_have_count(2)
    assert course.locator('#c-text > mark').count() == 0
    assert course.locator('#c-text').inner_text() == before
    shot(course, 'curs-evidentiat')


def test_answer_without_pictures_gets_those_of_its_paragraphs(page, server):
    page.evaluate("""async () => { const d = adaugaRaspuns('Pe cap estic, la accelerare busola arată un viraj spre nord, iar la decelerare spre sud: '
      + 'sunt erorile busolei.\\n\\n*Sursă: nav/p1-04/05*'); document.getElementById('gol').hidden = true; }""")
    expect(page.locator('.figuri-raspuns img').first).to_be_visible()
    shot(page, 'figuri-raspuns')


def test_course_ask_about_selection(course):
    select_text(course, 'calajul altimetrului')
    course.locator('#c-pop button', has_text='Întreabă').click()
    expect(course.locator('#chat')).to_be_visible()
    assert course.locator('#i-text').input_value() == '„calajul altimetrului” (met/10/02)\n\n'


def test_course_search_bookmark_pages(course):
    course.keyboard.press('Control+f')
    course.locator('#c-cauta').fill('givraj')
    course.locator('#c-gasite .c-gasit').first.click()
    expect(course.locator('#c-text')).not_to_contain_text('10.3. Calări')
    course.locator('#c-semn').click()
    expect(course.locator('#c-semn')).to_have_attribute('aria-pressed', 'true')
    before = course.locator('#c-text').inner_text()
    course.locator('#c-dupa-pag').click()
    course.wait_for_timeout(500)
    assert course.locator('#c-text').inner_text() != before
    expect(course.locator('#c-cuprins button.citit')).not_to_have_count(0)
    course.locator('#c-inapoi').click()
    expect(course.locator('.c-carte')).to_have_count(11)


def test_source_panel_opens_the_course(page):
    ask(page, 'q')
    answered(page)
    page.locator('.sursa').first.click()
    page.locator('#b-citeste').click()
    expect(page.locator('#c-text')).to_contain_text('QNH')
    expect(page.locator('#panou')).to_be_hidden()


# ---- sizes ----
@pytest.mark.parametrize('w,h', [(420, 520), (860, 700), (861, 700), (1024, 600), (1920, 1080), (2560, 1440)])
@pytest.mark.parametrize('dark', [False, True])
def test_window_sizes(server, browser, w, h, dark):
    server.signed_in = True
    ctx = browser.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if dark else 'light')
    pg = ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(server.url)
    expect(pg.locator('#app')).to_be_visible(timeout=20000)
    expect(pg.locator('html')).to_have_attribute('data-tema', 'dark' if dark else 'light')
    ask(pg, 'Ce este QNH?')
    answered(pg)
    no_sideways_scroll(pg)
    box = pg.locator('#compune').bounding_box()
    assert box['x'] >= 0 and box['x'] + box['width'] <= w and box['y'] + box['height'] <= h
    shot(pg, f"chat-{w}{'-d' if dark else ''}")
    if pg.locator('#b-arata').is_visible():
        pg.locator('#b-arata').click()
    pg.get_by_role('button', name='Chestionar', exact=True).click()
    if w <= 860:
        expect(pg.locator('#bara')).to_be_hidden()
    pg.locator('.q-cat summary').first.click()
    expect(pg.locator('.q').first).to_be_visible()
    no_sideways_scroll(pg)
    title = pg.locator('#chestionar h1').bounding_box()
    if pg.locator('#b-arata').is_visible():
        b = pg.locator('#b-arata').bounding_box()
        assert title['y'] >= b['y'] + b['height'] - 1 or title['x'] >= b['x'] + b['width']      # not under the button
    shot(pg, f"quiz-{w}{'-d' if dark else ''}")
    if pg.locator('#b-arata').is_visible():
        pg.locator('#b-arata').click()
    if os.path.exists(server.library.path):
        os.remove(server.library.path)
    pg.locator('#b-cursuri').click()
    pg.locator('.c-carte[data-curs=met]').wait_for()
    no_sideways_scroll(pg)
    shot(pg, f"raft-{w}{'-d' if dark else ''}")
    pg.locator('.c-carte[data-curs=met]').click()
    expect(pg.locator('#c-text')).not_to_be_empty()
    pg.wait_for_timeout(500)
    no_sideways_scroll(pg)
    shot(pg, f"curs-{w}{'-d' if dark else ''}")
    for x in ('#c-inapoi', '#c-curs', '#c-mic', '#c-mare', '#c-semn', '#c-panou'):
        b = pg.locator(x).bounding_box()
        assert b['x'] >= 0 and b['x'] + b['width'] <= w, x
    if w <= 860:        # the text is what one sees first on a narrow window
        expect(pg.locator('#c-lateral')).to_be_hidden()
    ctx.close()
    assert errors == []
