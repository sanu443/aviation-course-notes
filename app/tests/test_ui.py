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
    expect(a.locator('.text .sursa')).to_have_text(['Meteorologie › Calări STD (standard), QNH, QFE', 'Cunoașterea generală a aeronavei › Altimetrul'])
    expect(a.locator('.sursa-carte')).to_have_count(2)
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


def test_no_list_of_other_figures(page):
    ask(page, 'FIGURA')
    answered(page)
    expect(page.locator('.msg .text figure img')).to_have_count(4)
    assert page.locator('details').count() == 0 and page.locator('.figuri-raspuns').count() == 0


def test_question_addresses_are_not_sources(page):
    page.evaluate("""() => { adaugaRaspuns('Întrebarea face parte din setul oficial. chest/05/01 · *Sursă: met/10/02*');
      document.getElementById('gol').hidden = true; }""")
    b = page.locator('.msg .sursa')
    expect(b).to_have_count(1)
    expect(b).not_to_contain_text('Chestionar')


def test_stop(page):
    ask(page, 'LENT')
    expect(page.locator('.msg .text')).to_contain_text('rând lung', timeout=15000)
    page.locator('#b-opreste').click()
    expect(page.locator('#b-trimite')).to_be_visible(timeout=10000)
    expect(page.locator('.msg').last).to_contain_text('Răspunsul a fost oprit.')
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
    expect(page.locator('.sursa-carte')).to_have_count(2)        # the codes in the text are named by then
    before = page.locator('.msg .text').inner_html()
    page.reload()
    page.locator('.conv button', has_text='Identic?').first.click()
    expect(page.locator('.msg .text')).to_have_count(1)
    expect(page.locator('.sursa-carte')).to_have_count(2)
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
    page.locator('#s-tema').select_option('light')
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


def test_answer_without_pictures_gets_none_added(page, server):
    page.evaluate("""async () => { const d = adaugaRaspuns('Pe cap estic, la accelerare busola arată un viraj spre nord, iar la decelerare spre sud: '
      + 'sunt erorile busolei.\\n\\n*Sursă: nav/p1-04/05*'); document.getElementById('gol').hidden = true; }""")
    expect(page.locator('.msg .surse')).to_be_visible()
    assert page.locator('.msg .text img').count() == 0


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
    expect(course.locator('.c-carte')).to_have_count(10)


def test_answer_opens_its_source_with_the_paragraph_highlighted(page):
    ask(page, 'BUSOLA')
    answered(page)
    card = page.locator('.surse .sursa-carte')
    expect(card).to_have_count(1)
    expect(card).to_contain_text('Navigație')
    expect(card).to_contain_text('Arată paragraful')
    expect(page.locator('.msg .text .sursa').first).to_contain_text('Navigație ›')
    expect(page.locator('#panou')).to_be_visible()                 # opened by itself
    expect(page.locator('#panou-curs')).to_contain_text('Navigație ›')
    mark = page.locator('#panou-text .evidentiat')
    expect(mark).to_have_count(1)
    expect(mark).to_contain_text('Erorile cauzate de accelerații sunt maxime')
    expect(mark).to_be_in_viewport()
    expect(page.locator('#panou-nav')).to_be_visible()
    assert page.locator('#panou').bounding_box()['width'] >= 560
    shot(page, 'sursa-evidentiata')
    page.locator('#b-panou').click()
    card.click()
    expect(page.locator('#panou-text .evidentiat')).to_be_in_viewport()


def test_panel_width_is_kept(page):
    ask(page, 'BUSOLA')
    answered(page)
    box = page.locator('#panou-maner').bounding_box()
    page.mouse.move(box['x'] + 4, 300)
    page.mouse.down()
    page.mouse.move(560, 300, steps=6)
    page.mouse.up()
    w = page.locator('#panou').bounding_box()['width']
    assert w > 590
    page.reload()
    expect(page.locator('#app')).to_be_visible(timeout=20000)
    page.locator('#lista .conv').first.click()
    page.locator('.sursa-carte').first.click()
    assert abs(page.locator('#panou').bounding_box()['width'] - w) < 3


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
    import main
    main.set_settings(tema='dark' if dark else 'light')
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


# ---- asking without copying by hand: right-click menus, buttons, the way back ----
def menu(page):
    return page.locator('#ctx button').all_inner_texts()


def test_right_click_on_a_course_selection(course):
    select_text(course, 'calajul altimetrului')
    r = course.evaluate('(() => { const r = getSelection().getRangeAt(0).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()')
    course.mouse.click(r[0], r[1], button='right')                  # on the chosen words, as a person would
    expect(course.locator('#ctx')).to_be_visible()
    assert menu(course) == ['Întreabă asistentul despre textul ales', 'Explică-mi textul ales', 'Evidențiază', 'Adaugă o notă', 'Copiază']
    shot(course, 'meniu-clic-dreapta')
    course.locator('#ctx button', has_text='Explică-mi textul ales').click()
    expect(course.locator('#ctx')).to_be_hidden()
    expect(course.locator('#mesaje .msg.user')).to_have_text('Explică-mi pe înțeles acest fragment din curs: „calajul altimetrului” (met/10/02)')
    answered(course)
    expect(course.locator('#b-inapoi-curs')).to_be_visible()
    shot(course, 'intrebare-din-curs')
    course.locator('#b-inapoi-curs').click()                        # back where the reading stopped
    expect(course.locator('#c-text')).to_be_visible()
    expect(course.locator('#c-text')).to_contain_text('calajul altimetrului')
    course.locator('#b-nou').click()
    expect(course.locator('#b-inapoi-curs')).to_be_hidden()


def test_course_pop_explains_at_once(course):
    select_text(course, 'calajul altimetrului')
    course.locator('#c-pop button', has_text='Explică').click()
    expect(course.locator('#mesaje .msg.user')).to_contain_text('„calajul altimetrului” (met/10/02)')
    answered(course)


def test_ask_about_the_open_page(course):
    course.locator('#c-intreaba').click()
    expect(course.locator('#chat')).to_be_visible()
    value = course.locator('#i-text').input_value()
    assert value.startswith('Despre pagina „') and value.endswith('” (met/10/02): ')
    expect(course.locator('#i-text')).to_be_focused()
    course.locator('#b-inapoi-curs').click()
    course.locator('#c-foaie').click(button='right', position={'x': 30, 'y': 300})
    assert menu(course)[0] == 'Întreabă asistentul despre această pagină' and 'semn de carte' in menu(course)[1]
    course.keyboard.press('Escape')
    expect(course.locator('#ctx')).to_be_hidden()


def test_right_click_in_the_conversation(page):
    ask(page, 'Ce e QNH?')
    answered(page)
    page.locator('#mesaje .msg .text').last.click(button='right', position={'x': 8, 'y': 8})
    assert menu(page) == ['Copiază răspunsul']
    page.locator('#ctx button').click()
    assert 'presiunea redusă' in page.evaluate('navigator.clipboard.readText()')
    page.evaluate("""() => { const p = document.querySelector('#mesaje .msg:not(.user) .text strong'), r = new Range();
      r.selectNodeContents(p); getSelection().removeAllRanges(); getSelection().addRange(r); }""")
    page.locator('#mesaje .msg:not(.user) .text strong').click(button='right')
    assert menu(page) == ['Întreabă asistentul despre textul ales', 'Explică-mi textul ales', 'Copiază']
    page.locator('#ctx button').first.click()
    assert page.locator('#i-text').input_value() == '„QNH”\n\n'
    page.locator('#i-text').click(button='right')                   # a text box keeps the menu of Windows (paste)
    expect(page.locator('#ctx')).to_be_hidden()
    page.locator('#i-text').fill('')
    page.locator('.conv').first.click(button='right')
    assert menu(page) == ['Deschide', 'Redenumește', 'Șterge']
    page.mouse.click(600, 300)
    expect(page.locator('#ctx')).to_be_hidden()


@pytest.mark.parametrize('tab,kind', [(None, 'chestionarul oficial al Aeroclubului României'), ('Barza', 'chestionarul neoficial „Teste de la Aerodrom Barza”')])
def test_ask_about_a_quiz_question_names_its_source(page, tab, kind):
    page.get_by_role('button', name='Chestionar', exact=True).click()
    if tab:
        page.get_by_role('tab', name=tab).click()
    page.locator('.q-cat summary').first.click()
    first = page.locator('.q').first
    first.locator('.q-intreaba').click()
    sent = page.locator('#mesaje .msg.user').inner_text()
    assert sent.startswith('Explică-mi întrebarea ') and kind in sent and 'Răspuns indicat: ' in sent and '\na) ' in sent
    answered(page)
    page.get_by_role('button', name='Chestionar', exact=True).click()
    page.locator('.q .q-text').first.click(button='right')
    assert menu(page) == ['Cere explicația asistentului', 'Copiază întrebarea']
    shot(page, 'meniu-chestionar' + ('-barza' if tab else ''))


def test_asking_from_quiz_or_course_starts_a_new_conversation(page, server):
    ask(page, 'Ce e QNH?')
    answered(page)
    first = page.locator('.conv.activ').inner_text()
    page.get_by_role('button', name='Chestionar', exact=True).click()
    page.locator('.q-cat summary').first.click()
    page.locator('.q .q-intreaba').first.click()
    answered(page)
    expect(page.locator('#mesaje .msg.user')).to_have_count(1)          # not a follow-up of „Ce e QNH?"
    expect(page.locator('.conv.activ')).not_to_have_text(first)
    if os.path.exists(server.library.path):
        os.remove(server.library.path)
    page.locator('#b-cursuri').click()
    page.locator('.c-carte[data-curs=met]').click()
    page.locator('#c-intreaba').click()
    expect(page.locator('#mesaje .msg')).to_have_count(0)
    expect(page.locator('#gol')).to_be_visible()


def test_only_light_and_dark_themes_light_by_default(page):
    assert [o.get_attribute('value') for o in page.locator('#s-tema option').all()] == ['light', 'dark']
    page.evaluate("tema('solarized')")                 # a value saved by an older version
    expect(page.locator('html')).to_have_attribute('data-tema', 'light')
    import main
    assert main.settings.__module__ == 'main' and "'tema': 'light'" in open(main.__file__, encoding='utf-8').read()


def test_each_course_page_is_named_once_in_an_answer(page):
    page.evaluate("""() => { adaugaRaspuns('Primul paragraf (met/10/02).\\n\\nAl doilea (met/10/02, cga/09/05).\\n\\n'
      + 'Al treilea (met/10/02).\\n\\n*Surse: met/10/02, cga/09/05*'); document.getElementById('gol').hidden = true; }""")
    t = page.locator('.msg .text').last
    expect(t.locator('.sursa')).to_have_count(2)
    expect(page.locator('.msg .sursa-carte')).to_have_count(2)
    assert '()' not in t.inner_text() and 'Surse' not in t.inner_text() and 'Al treilea.' in t.inner_text()


def test_model_is_chosen_in_the_question_box(page, server):
    expect(page.locator('#model-nume')).to_have_text('Implicit')
    expect(page.locator('#meniu')).to_be_hidden()
    page.locator('#b-model').click()
    m = page.locator('#meniu-model')
    expect(m).to_be_visible()
    expect(m.locator('button')).to_have_count(2)
    expect(m.locator('button.activ')).to_contain_text('Implicit')
    shot(page, 'alege-model')
    m.locator('button', has_text='Model A').click()
    expect(m).to_be_hidden()
    expect(page.locator('#model-nume')).to_have_text('Model A')
    expect(page.locator('#s-model')).to_have_value('model-a')
    page.reload()
    expect(page.locator('#model-nume')).to_have_text('Model A')
    page.locator('#b-model').click()
    page.keyboard.press('Escape')
    expect(page.locator('#meniu-model')).to_be_hidden()
    page.locator('#b-model').click()
    page.locator('#meniu-model button', has_text='Implicit').click()
    expect(page.locator('#model-nume')).to_have_text('Implicit')


def test_empty_screen_explains_without_suggesting_questions(page):
    expect(page.locator('#gol .indiciu')).to_contain_text('clic dreapta')
    expect(page.locator('#gol')).not_to_contain_text('Savannah')
    assert page.locator('#chat').get_by_text('documentele oficiale').count() == 0
    assert page.locator('#gol button').count() == 0


# ---- the journal for support ----
def test_save_the_journal_from_the_menu(page, server, tmp_path, monkeypatch):
    monkeypatch.setenv('ASISTENT_EXPORT', str(tmp_path))
    page.locator('#b-cont').click()
    page.locator('#b-jurnal').click()
    expect(page.locator('#jurnal-gata')).to_be_visible()
    expect(page.locator('#jurnal-gata p')).to_contain_text('este pe Desktop')
    shot(page, 'jurnal-salvat')
    files = os.listdir(tmp_path)
    assert len(files) == 1 and files[0].startswith('Asistent-jurnal-')
    page.locator('#b-jurnal-copiaza').click()
    expect(page.locator('#b-jurnal-copiaza')).to_have_text('Copiat')
    assert page.evaluate('navigator.clipboard.readText()').startswith('# Asistent Aeroclubul României: raport de diagnostic')
    page.locator('#jurnal-gata button.primary').click()
    expect(page.locator('#jurnal-gata')).to_be_hidden()


def test_an_error_offers_the_journal(page, server, tmp_path, monkeypatch):
    monkeypatch.setenv('ASISTENT_EXPORT', str(tmp_path))
    ask(page, 'EROARE')
    answered(page)
    expect(page.locator('.msg .error')).to_be_visible()
    assert page.locator('.msg .unelte button').all_inner_texts() == ['Încearcă din nou', 'Salvează Log-ul']
    shot(page, 'eroare-cu-jurnal')
    page.locator('.msg .unelte button', has_text='Log-ul').click()
    expect(page.locator('#jurnal-gata')).to_be_visible()
    with open(os.path.join(tmp_path, os.listdir(tmp_path)[0]), encoding='utf-8') as f:
        assert '"ev": "eroare"' in f.read()


def test_sign_in_screen_offers_the_journal_and_chatgpt(page, server):
    server.signed_in = False
    page.reload()
    expect(page.locator('#conectare')).to_be_visible(timeout=20000)
    expect(page.locator('#b-jurnal-conectare')).to_be_visible()
    expect(page.locator('#b-chatgpt')).to_be_visible()
    shot(page, 'conectare')
    server.signed_in = True


def test_script_errors_reach_the_journal(server, browser):
    import json
    import main
    ctx = browser.new_context()
    pg = ctx.new_page()
    pg.goto(server.url)
    expect(pg.locator('#app')).to_be_visible(timeout=20000)
    pg.evaluate("setTimeout(() => { throw new Error('stricat-de-test'); }, 0)")
    pg.wait_for_timeout(600)
    ctx.close()
    with open(main.log.path, encoding='utf-8') as f:
        assert any(x['ev'] == 'pagina_eroare' and 'stricat-de-test' in x['mesaj'] for x in map(json.loads, f))


# ---- ChatGPT plan: usage meter and alerts ----
def test_chatgpt_usage_meter_and_alerts(page, server):
    from conftest import wait_for
    from test_server import api
    api(server, 'conectare', furnizor='chatgpt')
    assert wait_for(lambda: api(server, 'conectare_stare')['stare'] == 'gata', 20)
    acc = server.chatgpt
    try:
        api(server, 'setari', model_chatgpt='gpt-x', consum_vazut=[])
        acc.env['FAKE_CODEX_USAGE'], acc._usage = '[76, 20]', (0, None)
        page.reload()
        meter = page.locator('#consum')
        expect(meter.locator('.fer')).to_have_count(2)
        expect(meter).to_contain_text('5 ore')
        expect(meter).to_contain_text('76%')
        expect(meter.locator('.fer.atentie')).to_have_count(1)
        alert = page.locator('#alerta-consum')
        expect(alert).to_be_visible()
        expect(alert).to_contain_text('76% din limita de 5 ore')
        expect(page.locator('#s-model option[value="gpt-x-luna"]')).to_have_text('GPT-X-Luna (recomandat, economic)')
        expect(page.locator('#s-model option[value="auto"]')).to_have_text('Implicit (consum mai mare)')
        shot(page, 'consum-alerta')
        page.locator('#b-economic').click()                     # „Treceți la GPT-X-Luna"
        expect(alert).to_be_hidden()
        expect(page.locator('#s-model')).to_have_value('gpt-x-luna')
        assert api(server, 'stare')['setari']['model_chatgpt'] == 'gpt-x-luna'
        page.reload()                                           # a dismissed alert does not come back for the same threshold
        expect(meter).to_contain_text('76%')
        expect(alert).to_be_hidden()
        acc.env['FAKE_CODEX_USAGE'] = '[92, 20]'                # read again after each answer
        ask(page, 'Ce e QNH?')
        answered(page)
        expect(alert).to_be_visible()
        expect(alert).to_have_class('critic')
        expect(alert).to_contain_text('Folosiți deja modelul cel mai economic')
        expect(page.locator('#b-economic')).to_be_hidden()
        page.locator('#b-alerta-inchide').click()
        acc.env['FAKE_CODEX_USAGE'], acc._usage = '[100, 30]', (0, None)
        page.reload()
        expect(alert).to_contain_text('Limita planului ChatGPT a fost atinsă')
    finally:
        api(server, 'setari', furnizor='github', model_chatgpt='gpt-6-luna', consum_vazut=[])
        acc.env.pop('FAKE_CODEX_USAGE', None)
        acc._usage = (0, None)
    page.reload()
    expect(page.locator('#plan-chatgpt')).to_be_hidden()
    expect(page.locator('#alerta-consum')).to_be_hidden()


# ---- sidebar: brand, width, search in messages ----
def test_brand_is_only_the_name(page):
    expect(page.locator('.marca b')).to_have_text('Asistent Aeroclubul României')
    assert 'Asistent de instruire' not in page.content()


def drag(page, handle, to_x):
    box = page.locator(handle).bounding_box()
    y = box['y'] + box['height'] / 2
    page.mouse.move(box['x'] + box['width'] / 2, y)
    page.mouse.down()
    page.mouse.move(to_x, y, steps=8)
    page.mouse.up()


def test_sidebar_width_is_dragged_clamped_kept_and_reset(page):
    w0 = page.locator('#bara').bounding_box()['width']
    drag(page, '#bara-maner', 400)
    w = page.locator('#bara').bounding_box()['width']
    assert abs(w - 400) < 8 and w > w0
    drag(page, '#bara-maner', 900)
    assert abs(page.locator('#bara').bounding_box()['width'] - 480) < 2
    drag(page, '#bara-maner', 10)
    assert abs(page.locator('#bara').bounding_box()['width'] - 220) < 2
    drag(page, '#bara-maner', 350)
    assert page.evaluate("localStorage.getItem('bara-latime')") is not None
    w = page.locator('#bara').bounding_box()['width']
    page.reload()
    expect(page.locator('#app')).to_be_visible(timeout=20000)
    assert abs(page.locator('#bara').bounding_box()['width'] - w) < 3
    no_sideways_scroll(page)
    page.locator('#bara-maner').dblclick()
    assert abs(page.locator('#bara').bounding_box()['width'] - w0) < 3
    assert page.evaluate("localStorage.getItem('bara-latime')") is None


def test_sidebar_handle_is_hidden_on_narrow_windows(page):
    page.set_viewport_size({'width': 800, 'height': 700})
    expect(page.locator('#bara-maner')).to_be_hidden()


def test_search_finds_words_inside_messages(page):
    ask(page, 'BUSOLA')
    answered(page)
    ask(page, 'altceva')
    answered(page)
    search = page.locator('#i-cauta')
    search.fill('ACCELERAȚI capurile')          # only in the answer; case and diacritics do not matter
    rows = page.locator('.conv')
    expect(page.locator('.conv small.fragment').first).to_be_visible()      # the search has answered (it waits 200 ms)
    expect(page.locator('.conv', has_text='altceva')).to_have_count(0)      # the list may hold older BUSOLA conversations
    n = rows.count()
    assert n >= 1
    expect(page.locator('.conv small.fragment')).to_have_count(n)
    expect(page.locator('.conv small.fragment').first).to_contain_text('accelera')
    search.fill('accelerati est')
    expect(page.locator('.conv small.fragment').first).to_be_visible()
    search.fill('accelerati cuvantinexistent')
    expect(page.locator('#lista p.gol')).to_have_text('Nicio conversație nu conține aceste cuvinte.')
    expect(page.locator('.conv')).to_have_count(0)
    search.fill('')
    expect(page.locator('.conv').first).to_be_visible()
    expect(page.locator('.conv small.fragment')).to_have_count(0)


# ---- crash notice, log folder ----
def crashed_page(server, browser):
    ctx = browser.new_context(viewport={'width': 1240, 'height': 820})
    pg = ctx.new_page()
    pg.goto(server.url)
    return ctx, pg


@pytest.mark.parametrize('button, saves', [('Nu acum', False), ('Salvează Log-ul', True)])
def test_crash_notice(server, browser, tmp_path, monkeypatch, button, saves):
    import main
    from test_server import api
    monkeypatch.setenv('ASISTENT_EXPORT', str(tmp_path))
    monkeypatch.setattr(main.log, 'previous', {'run': 'x'})
    ctx, pg = crashed_page(server, browser)
    try:
        expect(pg.locator('#cadere')).to_be_visible(timeout=20000)
        pg.locator('#cadere button', has_text=button).click()
        expect(pg.locator('#cadere')).to_be_hidden()
        if saves:
            expect(pg.locator('#jurnal-gata')).to_be_visible(timeout=10000)
            assert len(os.listdir(tmp_path)) == 1
        else:
            pg.wait_for_timeout(500)
            expect(pg.locator('#jurnal-gata')).to_be_hidden()
            assert os.listdir(tmp_path) == []
        assert not main.log.previous                      # answered once, not offered again
        assert api(server, 'stare')['cadere'] is False
    finally:
        ctx.close()


def test_no_crash_notice_normally(page):
    expect(page.locator('#cadere')).to_be_hidden()


def test_log_folder_menu_item(page, tmp_path, monkeypatch):
    monkeypatch.setenv('ASISTENT_EXPORT', str(tmp_path))
    page.locator('#b-cont').click()
    expect(page.locator('#b-jurnal-folder')).to_have_text('Folderul cu log-uri')
    with page.expect_response(lambda r: r.url.endswith('/api/jurnal_folder')) as r:
        page.locator('#b-jurnal-folder').click()
    assert r.value.json()['folder']
    expect(page.locator('#meniu')).to_be_hidden()
