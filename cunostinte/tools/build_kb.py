"""Build the progressive-disclosure knowledge base under kb/ from the course Markdown files.

Phase 1 (this script, deterministic, re-runnable):
  * fills empty alt text of the decorative header logo and of known undocumented figures
    in the source course .md files;
  * splits every course .md into chapter folders and size-bounded leaf files (verbatim text,
    logos and blank-page markers removed, image paths rewritten, breadcrumb header added);
  * writes a skeleton INDEX.md per chapter (only if it does not exist yet) and FIGURES.md per course.

Phase 2 (tools/build_indexes.py) aggregates the curated chapter indexes into the course
indexes, the root INDEX.md and GLOSSARY.md.

Usage:  python tools/build_kb.py [--force-chapter-index]
"""
import json
import os
import re
import shutil
import sys
import unicodedata
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, 'kb')
sys.stdout.reconfigure(encoding='utf-8')

COURSES = [
    # slug, folder prefix, Romanian title, English title
    ('cga', 'AR-NCCGA-ATO-A', 'Cunoașterea generală a aeronavei', 'Aircraft General Knowledge'),
    ('com', 'AR-NCCOM-ATO', 'Comunicații', 'Communications (radiotelephony)'),
    ('la', 'AR-NCLA-ATO', 'Legislație aeriană', 'Air Law'),
    ('met', 'AR-NCM-ATO', 'Meteorologie', 'Meteorology'),
    ('nav', 'AR-NCN-ATO', 'Navigație', 'Navigation (VFR + radio navigation)'),
    ('po', 'AR-NCPO-ATO-A', 'Proceduri operaționale', 'Operational Procedures'),
    ('ppz', 'AR-NCPPZ-ATO-A', 'Performanțe de zbor și planificarea zborului', 'Flight Performance & Planning'),
    ('pu', 'AR-NCPU-ATO', 'Performanțe umane', 'Human Performance'),
    ('pz', 'AR-NCPZ-ATO-A', 'Principiile zborului', 'Principles of Flight'),
    ('savannah', 'Savannah', 'ICP Savannah – manual de zbor (EN)', 'ICP Savannah aircraft flight manual'),
    ('ulm', 'Completari-examen-ULM', 'Completări pentru examenul ULM', 'ULM exam supplement (not an AR course)'),
    ('chest', 'AR-Chestionare-ULM', 'Chestionare de examen ULM', 'Exam question bank (multiple choice)'),
]

LOGO_ALT = 'Sigla Aeroclubul României (antet de pagină, decorativ)'
# Figures that had no description after PDF conversion (described manually).
MANUAL_ALTS = {
    '3621e1493d508bd789fec58ba8be9a40_img.jpg':
        'Hartă VFR secțională (FAA): linie izogonă întreruptă de declinație magnetică 14°E marcată cu săgeți, '
        'cu elevații de teren, lacuri și avertizare de turbulență severă (isogonic line on a VFR chart)',
    'fd38170a3981416226ab91f7437ba821_img.jpg':
        'Hartă de apropiere instrumentală ICAO – Iași (LRIA) NDB RWY 14: elevație aerodrom 411 ft, frecvențe '
        'turn 119.955/119.200, NDB ISI 351 și IAS 384, DME CH82X, MSA 25 NM, zone restricționate LRR/LRTRA, '
        'scară 1:500 000 (instrument approach chart example)',
}

MAX_LEAF = 12_000   # characters
MIN_LEAF = 2_500

IMG_MD = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')
IMG_HTML = re.compile(r'<img\b[^>]*>')
HEADING = re.compile(r'^(#{1,6})\s+(.*)$')
BLANK_PAGE = re.compile(r'(?i)SPA[ȚŢT]IU\s+L[ĂA]SAT\s+LIBER')
FIG_CAPTION = re.compile(r'^[*_\s]*(Fig(ura)?\.?\s*\d[\d.\-]*)', re.I)


def clean_heading(text):
    return re.sub(r'[*_`]+', '', text).strip()


def slugify(text, n=48):
    t = unicodedata.normalize('NFKD', clean_heading(text)).encode('ascii', 'ignore').decode()
    t = re.sub(r'[^a-zA-Z0-9]+', '-', t).strip('-').lower()
    return t[:n].rstrip('-') or 'sectiune'


def jpeg_size(path):
    with open(path, 'rb') as f:
        data = f.read()
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], 'big'), int.from_bytes(data[i + 5:i + 7], 'big')
        i += 2 + int.from_bytes(data[i + 2:i + 4], 'big')
    return 0, 0


def is_logo(path):
    w, h = jpeg_size(path)
    return 125 <= w <= 150 and 100 <= h <= 120 and os.path.getsize(path) < 3900


def find_course_md(folder):
    for f in os.listdir(folder):
        if f.endswith('.md'):
            return os.path.join(folder, f)
    raise FileNotFoundError(folder)


def fix_source_alts(md_path, folder):
    """Document undocumented images in the source file. Returns (logo file names, new text)."""
    with open(md_path, encoding='utf-8', newline='') as f:
        text = f.read()
    logos = {f for f in os.listdir(folder) if f.endswith('.jpg') and is_logo(os.path.join(folder, f))}

    def repl(m):
        alt, src = m.group(1), m.group(2)
        if alt.strip() and alt != LOGO_ALT:
            return m.group(0)
        if src in MANUAL_ALTS:
            return f'![{MANUAL_ALTS[src]}]({src})'
        if src in logos:
            return f'![{LOGO_ALT}]({src})'
        return m.group(0)

    new = IMG_MD.sub(repl, text)
    if new != text:
        with open(md_path, 'w', encoding='utf-8', newline='') as f:  # keep original line endings
            f.write(new)
    return logos, new.replace('\r\n', '\n')


def detect_chapters(lines):
    """Return list of dicts: start, number, part, title. Front matter gets number 0."""
    chapters = [{'start': 0, 'number': 0, 'part': 1, 'title': 'Front matter: cuprins, amendamente, introducere'}]
    part, last, pending_part_line = 1, 0, None
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if not m:
            continue
        hashes, text = m.group(1), clean_heading(m.group(2))
        if re.match(r'(?i)^PARTEA\b', text):
            pending_part_line = i
            continue
        if len(hashes) > 3:
            continue
        cm = re.match(r'^(\d+)\s*\.\s*(?!\d)(.+)$', text)
        if not cm:
            continue
        num = int(cm.group(1))
        if num == last + 1 or (num == 1 and last >= 2):
            if num == 1 and last >= 2:
                part += 1
            start = pending_part_line if (pending_part_line is not None and i - pending_part_line < 15) else i
            chapters.append({'start': start, 'number': num, 'part': part, 'title': text})
            last = num
            pending_part_line = None
    return chapters


def heading_rank(line):
    m = HEADING.match(line)
    if not m:
        return None
    text = clean_heading(m.group(2))
    nm = re.match(r'^(\d+(?:\.\d+)+)\.?\s', text + ' ')
    if nm:
        return nm.group(1).count('.') + 1
    return 5 + len(m.group(1))


def split_chunk(lines, lo, hi):
    """Recursively split lines[lo:hi] at the strongest headings until pieces fit MAX_LEAF."""
    size = sum(len(l) + 1 for l in lines[lo:hi])
    if size <= MAX_LEAF:
        return [(lo, hi)]
    ranks = [(i, heading_rank(lines[i])) for i in range(lo + 1, hi)]
    ranks = [(i, r) for i, r in ranks if r is not None and not BLANK_PAGE.search(lines[i])]
    if not ranks:
        return split_by_blocks(lines, lo, hi) if size > MAX_LEAF * 1.3 else [(lo, hi)]
    best = min(r for _, r in ranks)
    bounds = [lo] + [i for i, r in ranks if r == best] + [hi]
    out = []
    for a, b in zip(bounds, bounds[1:]):
        if b > a:
            out.extend(split_chunk(lines, a, b))
    return out


def split_by_blocks(lines, lo, hi):
    """Fallback for heading-less text: cut at blank lines or table-row boundaries near MAX_LEAF."""
    out, start, acc = [], lo, 0
    for i in range(lo, hi):
        acc += len(lines[i]) + 1
        nxt = lines[i + 1] if i + 1 < hi else ''
        boundary = not lines[i].strip() or (lines[i].startswith('|') and nxt.startswith('|')
                                             and not re.match(r'^\|[\s:|-]+\|\s*$', nxt))
        if acc >= MAX_LEAF * 0.8 and boundary and hi - i > 5:
            out.append((start, i + 1))
            start, acc = i + 1, 0
    out.append((start, hi))
    return out


def table_header_for(lines, a):
    """If line a continues a Markdown table, return that table's header + separator rows."""
    if a == 0 or not lines[a].startswith('|') or not lines[a - 1].startswith('|'):
        return []
    j = a - 1
    while j > 0 and lines[j - 1].startswith('|'):
        j -= 1
    return lines[j:j + 2]


def merge_small(lines, ranges):
    size = lambda r: sum(len(l) + 1 for l in lines[r[0]:r[1]])
    merged = []
    for r in ranges:
        if merged and (size(r) < MIN_LEAF or size(merged[-1]) < MIN_LEAF) \
                and size(merged[-1]) + size(r) <= MAX_LEAF * 1.25:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append(r)
    return merged


def first_heading(lines, lo, hi, fallback):
    for i in range(lo, hi):
        m = HEADING.match(lines[i])
        if m and not BLANK_PAGE.search(lines[i]) and not re.match(r'(?i)^PARTEA\b', clean_heading(m.group(2))):
            return clean_heading(m.group(2))
    return fallback


def rel_img(folder_name, src):
    return '../../../' + quote(folder_name) + '/' + quote(src)


def clean_leaf_lines(chunk, folder_name, logos):
    out = []
    for line in chunk:
        if BLANK_PAGE.search(line) and (line.startswith('#') or len(line) < 60):
            continue
        m = IMG_MD.fullmatch(line.strip())
        if m and m.group(2) in logos:
            continue
        line = IMG_MD.sub(lambda mm: mm.group(0) if mm.group(2).startswith(('http', '../'))
                          else f'![{mm.group(1)}]({rel_img(folder_name, mm.group(2))})', line)
        line = re.sub(r'src="([^"/]+\.jpg)"', lambda mm: f'src="{rel_img(folder_name, mm.group(1))}"', line)
        out.append(line)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip('\n')


def images_in(chunk, logos):
    imgs = []
    for idx, line in enumerate(chunk):
        for m in IMG_MD.finditer(line):
            if m.group(2) not in logos:
                imgs.append((idx, m.group(1), m.group(2)))
        for m in IMG_HTML.finditer(line):
            src = re.search(r'src="([^"]+)"', m.group(0))
            alt = re.search(r'alt="([^"]*)"', m.group(0))
            if src:
                imgs.append((idx, alt.group(1) if alt else '', src.group(1)))
    return imgs


def nearest_caption(chunk, idx):
    for d in (1, 2, 3, -1, -2, -3, 4, 5):
        j = idx + d
        if 0 <= j < len(chunk):
            s = chunk[j].strip()
            if FIG_CAPTION.match(s):
                return re.sub(r'[*_]+', '', s)[:160]
    return ''


def chapter_dir_name(ch, multipart):
    if ch['number'] == 0:
        return '00-front-matter'
    prefix = f"p{ch['part']}-" if multipart else ''
    title = re.sub(r'^\d+\s*\.\s*', '', ch['title'])
    return f"{prefix}{ch['number']:02d}-{slugify(title, 40)}"


def write_chapter_skeleton(ddir, ro, ch_title, src_rel, lo, hi, leaves, force):
    path = os.path.join(ddir, 'INDEX.md')
    if os.path.exists(path) and not force:
        return
    rows = '\n'.join(f"| [{l['file']}]({l['file']}) | TODO | TODO | {l['figures']} |" for l in leaves)
    heads = '\n'.join(f"- {l['file']}: " + ' · '.join(l['headings'][:25]) for l in leaves)
    content = f"""🧭 Path: [KB](../../../INDEX.md) › [{ro}](../INDEX.md) › {ch_title}

# {ch_title}

> Sursă: `{src_rel}` liniile {lo + 1}–{hi}

**Summary:** TODO

## Key facts

TODO

## Leaves

| File | Covers | Keywords (RO / EN) | Fig. |
|---|---|---|---|
{rows}

## Terms

TODO

<!-- curator-notes: headings per leaf (generated; delete this block after curation)
{heads}
-->
"""
    open(path, 'w', encoding='utf-8', newline='\n').write(content)


def write_figures(cdir, ro, folder, figures):
    out = [f"🧭 Path: [KB](../../INDEX.md) › [{ro}](INDEX.md) › Figuri\n",
           f"# Figuri – {ro}\n",
           f"{len(figures)} figuri (sigla decorativă din antet exclusă). *Legendă* = textul „Fig. …” din curs (RO); "
           "*Descriere* = alt-textul imaginii (generat automat la conversia PDF, EN, poate fi imprecis). "
           "Caută cu grep după număr de figură sau cuvânt cheie.\n",
           "| Capitol / leaf | Legendă (curs) | Descriere imagine | Imagine |",
           "|---|---|---|---|"]
    for f in figures:
        alt = f['alt'].replace('|', '/').replace('\n', ' ')[:220]
        cap = f['caption'].replace('|', '/')
        out.append(f"| [{f['chapter']}/{f['leaf']}]({f['chapter']}/{f['leaf']}) | {cap} | {alt} | "
                   f"[{f['src'][:8]}](../../{quote(folder)}/{quote(f['src'])}) |")
    open(os.path.join(cdir, 'FIGURES.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')


def build_course(slug, prefix, ro, en, force_index):
    folder = next(d for d in os.listdir(ROOT) if d.startswith(prefix) and os.path.isdir(os.path.join(ROOT, d)))
    md_path = find_course_md(os.path.join(ROOT, folder))
    logos, text = fix_source_alts(md_path, os.path.join(ROOT, folder))
    lines = text.split('\n')
    chapters = detect_chapters(lines)
    multipart = len({c['part'] for c in chapters}) > 1
    cdir = os.path.join(KB, slug)
    os.makedirs(cdir, exist_ok=True)
    for d in os.listdir(cdir):  # drop generated leaves, keep curated chapter INDEX.md
        p = os.path.join(cdir, d)
        if os.path.isdir(p):
            for f in os.listdir(p):
                if f != 'INDEX.md':
                    os.remove(os.path.join(p, f))
    src_rel = f'{folder}/{os.path.basename(md_path)}'
    manifest = {'slug': slug, 'folder': folder, 'source': src_rel, 'title_ro': ro, 'title_en': en, 'chapters': []}
    figures, kept = [], set()
    for ci, ch in enumerate(chapters):
        lo = ch['start']
        hi = chapters[ci + 1]['start'] if ci + 1 < len(chapters) else len(lines)
        dname = chapter_dir_name(ch, multipart)
        kept.add(dname)
        ddir = os.path.join(cdir, dname)
        os.makedirs(ddir, exist_ok=True)
        leaves = []
        for a, b in merge_small(lines, split_chunk(lines, lo, hi)):
            chunk = lines[a:b]
            body = clean_leaf_lines(table_header_for(lines, a) + chunk, folder, logos)
            if not body.strip():
                continue
            title = first_heading(lines, a, b, '')
            if not title:
                title = (leaves[-1]['title'].split(' (cont.)')[0] + ' (cont.)') if leaves else ch['title']
            fname = f"{len(leaves) + 1:02d}-{slugify(title)}.md"
            imgs = images_in(chunk, logos)
            header = (f"🧭 Path: [KB](../../../INDEX.md) › [{ro}](../INDEX.md) › [{ch['title']}](INDEX.md) › {title}\n\n"
                      f"> Sursă: `{src_rel}` liniile {a + 1}–{b} · {len(imgs)} figuri\n\n")
            open(os.path.join(ddir, fname), 'w', encoding='utf-8', newline='\n').write(header + body + '\n')
            heads = [clean_heading(HEADING.match(l).group(2)) for l in chunk
                     if HEADING.match(l) and not BLANK_PAGE.search(l)]
            leaves.append({'file': fname, 'title': title, 'lines': [a + 1, b], 'chars': len(body),
                           'figures': len(imgs), 'headings': heads[:40]})
            figures += [{'chapter': dname, 'leaf': fname, 'caption': nearest_caption(chunk, i), 'alt': alt, 'src': s}
                        for i, alt, s in imgs]
        manifest['chapters'].append({'dir': dname, 'number': ch['number'], 'part': ch['part'],
                                     'title': ch['title'], 'lines': [lo + 1, hi], 'leaves': leaves})
        write_chapter_skeleton(ddir, ro, ch['title'], src_rel, lo, hi, leaves, force_index)
    for d in os.listdir(cdir):
        p = os.path.join(cdir, d)
        if os.path.isdir(p) and d not in kept:
            shutil.rmtree(p)
    write_figures(cdir, ro, folder, figures)
    with open(os.path.join(cdir, '_manifest.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    n = sum(len(c['leaves']) for c in manifest['chapters'])
    big = max((l['chars'] for c in manifest['chapters'] for l in c['leaves']), default=0)
    print(f'{slug}: {len(chapters)} chapters, {n} leaves (max {big} chars), {len(figures)} figures, {len(logos)} logos')


def main():
    force = '--force-chapter-index' in sys.argv
    os.makedirs(KB, exist_ok=True)
    for c in COURSES:
        build_course(*c, force)


if __name__ == '__main__':
    main()
