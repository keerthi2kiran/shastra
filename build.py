# -*- coding: utf-8 -*-
"""Builds the shastra site. python -X utf8 build.py
docs/     the real site: one page per chapter
preview/  the same pages behind one index.html, for a private review page
changes.txt  every correction made to the typed text"""
import html, json, re, shutil
from pathlib import Path
from fixes import WORDS, STRAY_NOT_IN, STRAY_KEEP
from chapters import CHAPTERS, GROUPS
import ratnakara

HERE = Path(__file__).parent
KN = str.maketrans('೦೧೨೩೪೫೬೭೮೯', '0123456789')
TO_KN = str.maketrans('0123456789', '೦೧೨೩೪೫೬೭೮೯')
NUM = re.compile(r'॥\s*([೦-೯]+(?:-[೦-೯]+)?)\s*॥(\]?)\s*$')
esc = html.escape
log = []

def load(n):
    p = HERE / f'source/natyashastra/natyashastra_chapter_{n}.txt'
    if not p.exists(): return None
    t = p.read_text(encoding='utf-8').replace('\u200d', '')
    for ch, old, new in WORDS:
        if ch == n:
            assert old in t, (ch, old)
            log.append((n, old.strip(), new.strip(), t.count(old))); t = t.replace(old, new)
    if n not in STRAY_NOT_IN:
        def stray(m):
            w = m[0]
            if any(k in w for k in STRAY_KEEP): return w
            new = re.sub(r'([ಿೀುೂೃೇೈೋೌ])ಅ', r'\1', w)
            log.append((n, w, new, 1)); return new
        t = re.sub(r'\S*[ಿೀುೂೃೇೈೋೌ]ಅ\S*', stray, t)
    t = re.sub(r'॥\s*\n\s*\n([೦-೯]+॥)', r'॥ \1', t)      # a number left alone on its own line
    t = re.sub(r'\s*\n\s*(॥\s*[೦-೯]+\s*॥)', r' \1', t)       # a number at the start of the next line
    return re.sub(r'(॥\s*[೦-೯]+)[ \t]*(?=\n)', r'\1॥', t)  # number with no closing ॥

def syl(s): return len(re.findall(r'[ಅ-ಔ]|[ಕ-ಹ](?!್)', s))

def blocks(t):
    """('v', number or None, lines) for shlokas, ('p', None, text) for prose, ('c', None, text) for the closing line."""
    lines = [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n')][1:]
    while not lines[0] or lines[0].startswith(('ಭರತಮುನಿಪ್ರಣೀತಂ', 'ಅಥ ')) and 'ಧ್ಯಾಯಃ' in lines[0] or lines[0].startswith(('ಭರತಮುನಿ', 'ಚತುರ್ವಿಂಶೋ')): lines.pop(0)
    out, chunk = [], []
    def prose(ls):
        cur = ''
        for l in ls:
            cur = cur[:-1] + l if re.search(r'[\u0c80-\u0cff]-$', cur) and not re.search(r'(ಃ|ಥಾ|ತ್ರ|ಚ್ಯತೇ|ಹ)-$', cur) else (cur + ' ' + l).strip()
            if re.search(r'( -|(ಃ|ಥಾ|ತ್ರ|ಚ್ಯತೇ)-)$', l): out.append(('p', None, cur)); cur = ''
        if cur: out.append(('p', None, cur))
    def flush():
        nonlocal chunk
        if not chunk: return
        c, chunk = chunk, []
        if any(re.match(r'[।॥]?\s*ಇತಿ (ಶ್ರೀ)?ಭಾ?ರತೀಯೇ|॥ ಇತಿ ಜಾತಿವಿಕಲ್ಪಾ|॥ ನಾಟ್ಯಶಾಸ್ತ್ರಂ ಸಂಪೂರ್ಣ', x) for x in c):
            i = next(i for i, x in enumerate(c) if re.match(r'[।॥]?\s*(ಇತಿ|ನಾಟ್ಯ)', x))
            if i: chunk = c[:i]; flush()
            out.append(('c', None, ' '.join(c[i:]).strip('।॥ '))); return
        m = NUM.search(c[-1])
        if not m and not re.search(r'॥\]?$', c[-1]): prose(c); return
        i = len(c) - 1
        while i > 0:
            a, b = c[i - 1], c[i]
            if re.search(r'( -|(ಃ|ಥಾ|ತ್ರ|ಚ್ಯತೇ)-)$', a) and not re.search(r'ರೇ -$', a): break
            near = abs(syl(a) - syl(b)) <= (3 if i < len(c) - 1 else 9)  # the halves of an arya differ
            if len(c) <= 4 and not any(re.search(r'( -|(ಃ|ಥಾ|ತ್ರ|ಚ್ಯತೇ)-)$', x) for x in c) and max(map(syl, c)) <= 34 and min(map(syl, c)) > 5: i = 0; break
            if not near or len(c) - i >= 6: break
            i -= 1
        prose(c[:i])
        v = c[i:]; num = None
        if m: num = m[1]; v[-1] = v[-1][:m.start()].strip() + m[2]
        # a blank line inside a shloka: its first half stands alone, without a number
        if num and len(v) == 1 and out and out[-1][0] == 'v' and not out[-1][1] and len(out[-1][2]) == 1: v = out.pop()[2] + v
        out.append(('v', num, v))
    for l in lines:
        if not l: flush(); continue
        chunk.append(l)
        if NUM.search(l): flush()
    flush()
    return out

HEAD = '''<!DOCTYPE html>
<html lang="kn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{meta}<link rel="icon" href="{r}img/icon.png">
<link rel="stylesheet" href="{r}style.css">
<script src="{r}site.js" defer></script>
{extra}</head>
<body>
<header>
<a class="logo" href="{r}index.html"><img src="{r}img/logo.png" alt="" width="388" height="484"><span>ಶಾಸ್ತ್ರಗ್ರಂಥಗಳು</span></a>
<nav>
<a href="{r}natyashastra/index.html">ನಾಟ್ಯಶಾಸ್ತ್ರ</a>
<a href="{r}ratnakara/index.html">ರತ್ನಾಕರ</a>
<a href="{r}search.html">ಹುಡುಕಿ</a>
<button id="theme" type="button" aria-label="ಬೆಳಕು / ಕತ್ತಲೆ"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor"/></svg></button>
</nav>
</header>
<main{attr}>
'''
FOOT = '''</main>
<footer><a href="https://rasarnava.org/">ರಸಾರ್ಣವ · rasarnava.org</a></footer>
</body>
</html>
'''
def page(path, title, body, desc='', attr=''):
    r = '../' * path.count('/')
    meta = f'<meta name="description" content="{esc(desc)}">\n' if desc else ''
    pages[path] = HEAD.format(title=esc(title), r=r, meta=meta, extra='{extra}', attr=attr) + body + FOOT
pages, search = {}, []

data = {n: load(n) for n in CHAPTERS}
counts = {}
for n, t in data.items():
    if t is None: continue
    name, topic = CHAPTERS[n]
    seen, h, pend = {}, [], []
    for kind, num, x in blocks(t):
        if kind == 'v':
            body = '<br>'.join(map(esc, x))
            plain = ' '.join(x)
            if num:
                a = num.translate(KN); seen[a] = seen.get(a, 0) + 1
                i = a if seen[a] == 1 else f'{a}b'
                h.append(f'<p class="v" id="{i}">{body} <a class="n" href="#{i}" title="{n}.{a}">॥ {num} ॥</a></p>')
                for q in pend: search.append([n, i, q])
                pend = []; search.append([n, i, plain])
            else: h.append(f'<p class="v">{body}</p>'); pend.append(plain)
        elif kind == 'p': h.append(f'<p class="p">{esc(x)}</p>'); pend.append(x)
        else: h.append(f'<p class="c">{esc(x)}</p>')
    for q in pend: search.append([n, i, q])
    counts[n] = sum(seen.values())
    have = [k for k in CHAPTERS if data[k]]
    j = have.index(n)
    def nb(k, cls, lab): return f'<a class="{cls}" href="{k}.html"><small>{lab}</small>{k}. {CHAPTERS[k][0]}</a>'
    foot = '<nav class="next">' + (nb(have[j-1], 'prev', 'ಹಿಂದಿನ ಅಧ್ಯಾಯ') if j else '<span></span>') + (nb(have[j+1], 'nxt', 'ಮುಂದಿನ ಅಧ್ಯಾಯ') if j + 1 < len(have) else '') + '</nav>\n'
    tools = (f'<div class="tools"><a href="index.html">ಅಧ್ಯಾಯಗಳು</a><form class="go" data-ch="{n}"><input id="goto" inputmode="numeric" autocomplete="off" size="4" placeholder="ಶ್ಲೋಕ" aria-label="ಶ್ಲೋಕದ ಸಂಖ್ಯೆ"><button type="button">ಹೋಗಿ</button></form>'
             '<span class="size"><button type="button" data-size="-1" aria-label="ಅಕ್ಷರ ಚಿಕ್ಕದು">ಅ−</button><button type="button" data-size="1" aria-label="ಅಕ್ಷರ ದೊಡ್ಡದು">ಅ+</button></span></div>\n')
    page(f'natyashastra/{n}.html', f'{n}. {name} · ನಾಟ್ಯಶಾಸ್ತ್ರ',
         f'<div class="top"><p>ನಾಟ್ಯಶಾಸ್ತ್ರ, ಅಧ್ಯಾಯ {n}</p><h1>{name}</h1><p>{topic}</p></div>\n{tools}<article>\n' + '\n'.join(h) + f'\n</article>\n{foot}',
         f'ಭರತಮುನಿಯ ನಾಟ್ಯಶಾಸ್ತ್ರ, ಅಧ್ಯಾಯ {n}: {name}. {topic}.', f' class="read" data-ch="{n}"')

rows, starts = '', [g for g, _ in GROUPS] + [99]
for (g, title), end in zip(GROUPS, starts[1:]):
    rows += f'<section><h2>{title}</h2><ol>\n'
    for n in range(g, min(end, 38)):
        name, topic = CHAPTERS[n]
        inner = f'<b>{n}</b><span><strong>{name}</strong>{topic}</span>'
        rows += (f'<li><a href="{n}.html">{inner}<i>{counts[n]} ಶ್ಲೋಕ</i></a></li>\n' if data[n] else f'<li class="soon">{inner}<i>ಶೀಘ್ರದಲ್ಲೇ</i></li>\n')
    rows += '</ol></section>\n'
box = '<form class="find" action="{r}search.html"><input id="q{k}" name="q" type="search" aria-label="ಹುಡುಕಿ" placeholder="ಪದ, ಅಥವಾ 28.21"><button>ಹುಡುಕಿ</button></form>\n'
page('natyashastra/index.html', 'ನಾಟ್ಯಶಾಸ್ತ್ರ',
     f'<div class="top"><h1>ನಾಟ್ಯಶಾಸ್ತ್ರ</h1><p>ಭರತಮುನಿ ಪ್ರಣೀತ. ಸಂಸ್ಕೃತ ಮೂಲ, ಕನ್ನಡ ಲಿಪಿಯಲ್ಲಿ.</p></div>\n' + box.format(r='../', k=1) + f'<div class="toc">\n{rows}</div>\n',
     'ಭರತಮುನಿಯ ನಾಟ್ಯಶಾಸ್ತ್ರದ ಸಂಸ್ಕೃತ ಮೂಲ, ಕನ್ನಡ ಲಿಪಿಯಲ್ಲಿ, ಅಧ್ಯಾಯಗಳಾಗಿ.')
page('index.html', 'ಶಾಸ್ತ್ರಗ್ರಂಥಗಳು',
     f'''<h1 class="hide">ಶಾಸ್ತ್ರಗ್ರಂಥಗಳು</h1>
<div class="books">
<a class="book" href="natyashastra/index.html"><p class="open">ಪ್ರಣಮ್ಯ ಶಿರಸಾ ದೇವೌ ಪಿತಾಮಹಮಹೇಶ್ವರೌ ।<br>ನಾಟ್ಯಶಾಸ್ತ್ರಂ ಪ್ರವಕ್ಷ್ಯಾಮಿ ಬ್ರಹ್ಮಣಾ ಯದುದಾಹೃತಮ್ ॥</p><h2>ನಾಟ್ಯಶಾಸ್ತ್ರ</h2><p>ಭರತಮುನಿ</p><p class="fact">{len(counts)} ಅಧ್ಯಾಯಗಳು, {sum(counts.values()):,} ಶ್ಲೋಕಗಳು</p></a>
<a class="book two" href="ratnakara/index.html"><p class="open">ಬ್ರಹ್ಮಗ್ರಂಥಿಜಮಾರುತಾನುಗತಿನಾ ಚಿತ್ತೇನ ಹೃತ್ಪಂಕಜೇ<br>ಸೂರೀಣಾಮನುರಂಜಕಃ ಶ್ರುತಿಪದಂ ಯೋಽಯಂ ಸ್ವಯಂ ರಾಜತೇ ।<br>ಯಸ್ಮಾದ್ ಗ್ರಾಮವಿಭಾಗವರ್ಣರಚನಾಽಲಂಕಾರಜಾತಿಕ್ರಮೋ<br>ವಂದೇ ನಾದತನುಂ ತಮುದ್ಧುರಜಗದ್ಗೀತಂ ಮುದೇ ಶಂಕರಮ್ ॥</p><h2>ಸಂಗೀತರತ್ನಾಕರ</h2><p>ಶಾರ್ಙ್ಗದೇವ</p><p class="fact">7 ಅಧ್ಯಾಯಗಳು. ಅಧ್ಯಾಯ 1 ರಿಂದ 4 ರ ಕನ್ನಡ ಅನುವಾದ, ಉಳಿದವು ಶೀಘ್ರದಲ್ಲೇ</p></a>
</div>
''' + box.format(r='', k=0), 'ಸಂಗೀತ ಮತ್ತು ನಾಟ್ಯದ ಶಾಸ್ತ್ರಗ್ರಂಥಗಳು ಕನ್ನಡದಲ್ಲಿ.')
RN = ratnakara.CHAPTERS
NOTE = 'ಇಂಗ್ಲಿಷ್ ಅನುವಾದದಿಂದ ಮಾಡಿದ ಕನ್ನಡ ಅನುವಾದ. ಇದರ ಪರಿಶೀಲನೆ ಇನ್ನೂ ಬಾಕಿ ಇದೆ.'
rparts, questions = ratnakara.load()
rows, old = '', (0, '')
for c in range(1, 8):
    mine = [p for p in rparts if p['ch'] == c]
    rows += f'<section><h2>ಅಧ್ಯಾಯ {c}: {RN[c-1]}' + ('' if mine else ' <i>ಶೀಘ್ರದಲ್ಲೇ</i>') + '</h2>\n'
    sec = None
    for p in mine:
        if p['sec'] != sec:
            rows += ('</ol>' if sec else '') + (f'<h3>{esc(p["sec"])}</h3>' if p['sec'] else '') + '<ol>\n'; sec = p['sec']
        show = [x for k, x in enumerate(p['topics']) if k < 4 or x.startswith('ಪ್ರಕರಣ')]
        t = '; '.join(show) + (' …' if len(p['topics']) > len(show) else '')
        rows += f'<li><a href="{p["id"]}.html"><span><strong>{esc(p["part"] or "ಪೂರ್ತಿ ಪ್ರಕರಣ")}</strong>{esc(t)}</span></a></li>\n'
    rows += ('</ol>' if mine else '') + '</section>\n'
page('ratnakara/index.html', 'ಸಂಗೀತರತ್ನಾಕರ',
     f'<div class="top"><h1>ಸಂಗೀತರತ್ನಾಕರ</h1><p>ಶಾರ್ಙ್ಗದೇವ ವಿರಚಿತ. {NOTE}</p></div>\n<div class="toc">\n{rows}</div>\n',
     'ಶಾರ್ಙ್ಗದೇವನ ಸಂಗೀತರತ್ನಾಕರದ ಕನ್ನಡ ಅನುವಾದ.')
rnames = {}
for j, p in enumerate(rparts):
    label = f'ರತ್ನಾಕರ {p["ch"]}: {p["name"]}' + (f', {p["part"]}' if p['part'] else '')
    rnames['r' + p['id']] = label
    search.extend(['r' + p['id'], i, t] for i, t in p['rows'])
    def nb(q, cls, lab): return f'<a class="{cls}" href="{q["id"]}.html"><small>{lab}</small>{esc(q["name"])}{", " + esc(q["part"]) if q["part"] else ""}</a>'
    foot = '<nav class="next">' + (nb(rparts[j-1], 'prev', 'ಹಿಂದಿನದು') if j else '<span></span>') + (nb(rparts[j+1], 'nxt', 'ಮುಂದಿನದು') if j + 1 < len(rparts) else '<span class="nxt">ಅಧ್ಯಾಯ 5: ಶೀಘ್ರದಲ್ಲೇ</span>') + '</nav>\n'
    tools = ('<div class="tools"><a href="index.html">ಪರಿವಿಡಿ</a><span class="size"><button type="button" data-size="-1" aria-label="ಅಕ್ಷರ ಚಿಕ್ಕದು">ಅ−</button>'
             '<button type="button" data-size="1" aria-label="ಅಕ್ಷರ ದೊಡ್ಡದು">ಅ+</button></span></div>\n')
    page(f'ratnakara/{p["id"]}.html', f'{label} · ಸಂಗೀತರತ್ನಾಕರ', f'{tools}<article class="rat">\n{p["body"]}\n<p class="key">{NOTE}</p>\n</article>\n{foot}', f'ಸಂಗೀತರತ್ನಾಕರ ಕನ್ನಡ ಅನುವಾದ: {label}.', ' class="read"')

page('search.html', 'ಹುಡುಕಿ · ಶಾಸ್ತ್ರಗ್ರಂಥಗಳು',
     '<div class="top"><h1>ಹುಡುಕಿ</h1><p>ಕನ್ನಡದಲ್ಲಿ ಅಥವಾ <span lang="en">English</span> ಅಕ್ಷರಗಳಲ್ಲಿ ಬರೆಯಿರಿ: ಮೂರ್ಚ್ಛನಾ, <span lang="en">murchana</span>, ಅಥವಾ ಶ್ಲೋಕದ ಸಂಖ್ಯೆ 28.21</p></div>\n' + box.format(r='', k=2) + '<p id="count" role="status"></p><div id="hits"></div>\n', attr=' class="search"')

def write(folder, extra_for):
    out = HERE / folder
    if out.exists(): shutil.rmtree(out)
    shutil.copytree(HERE / 'static', out)
    (out / 'natyashastra').mkdir(); (out / 'ratnakara').mkdir()
    for p, t in pages.items(): (out / p).write_text(t.replace('{extra}', extra_for(p)), encoding='utf-8')
    (out / 'search.json').write_text(json.dumps({'names': {**{n: c[0] for n, c in CHAPTERS.items()}, **rnames}, 'v': search}, ensure_ascii=False, separators=(',', ':')).replace('],[', '],\n['), encoding='utf-8')
write('docs', lambda p: '')
(HERE / 'docs/CNAME').write_text('shastra.rasarnava.org\n', encoding='utf-8'); (HERE / 'docs/.nojekyll').write_text('', encoding='utf-8')
SEARCH = '<meta name="claude:search" content="A reading site in Kannada for old treatises on music and theatre. It holds the Natyashastra in Kannada script, chapter by chapter with a link for every verse, a Kannada translation of the first four chapters of the Sangita Ratnakara, search in Kannada or English letters, and light and dark colours. Also called: Shastra books, Natya Shastra in Kannada.">\n'
write('preview', lambda p: '<script src="preview.js" defer></script>\n' if p == 'index.html' else '')
i = HERE / 'preview/index.html'
i.write_text(i.read_text(encoding='utf-8').replace('</title>\n', '</title>\n' + SEARCH, 1), encoding='utf-8')
(HERE / 'docs/preview.js').unlink()
(HERE / 'changes.txt').write_text('\n'.join(f'{n}\t{a}\t→\t{b}' + (f'\t({c} places)' if c > 1 else '') for n, a, b, c in sorted(log, key=lambda x: x[0])).replace('\n\n', ' '), encoding='utf-8')
print(len(rparts), 'Ratnakara parts,', questions, 'question boxes left out')
print(len(counts), 'chapters', sum(counts.values()), 'shlokas', len(log), 'corrections', len(search), 'search rows')
