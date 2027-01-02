# -*- coding: utf-8 -*-
"""Sangita Ratnakara pages, from the parts made by code/ratnakara/tools/web.py in the song repo (copied to source/ratnakara/)."""
import html, re
from pathlib import Path
HERE = Path(__file__).parent
CHAPTERS = ['ಸ್ವರಗತಾಧ್ಯಾಯ', 'ರಾಗವಿವೇಕಾಧ್ಯಾಯ', 'ಪ್ರಕೀರ್ಣಕಾಧ್ಯಾಯ', 'ಪ್ರಬಂಧಾಧ್ಯಾಯ', 'ತಾಲಾಧ್ಯಾಯ', 'ವಾದ್ಯಾಧ್ಯಾಯ', 'ನರ್ತನಾಧ್ಯಾಯ']
text = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub('<.*?>', '', x.replace('<br>', ' ')))).strip()

def load():
    parts, questions = [], 0
    # the opening pages (1-0a, 1-0b, 2-0) come first, the appendices (1-a1...) after chapter 1
    for f in sorted((HERE / 'source/ratnakara').glob('*.html'), key=lambda f: ('-0' not in f.stem, f.stem)):
        m = f.read_text(encoding='utf-8'); m = m[m.index('<main>') + 6:m.index('</main>')]
        # for readers: no questions to the reviewer, no scans
        m, n = re.subn(r'<div class="q">.*?</div>', '', m, flags=re.S); questions += n
        m = re.sub(r'<p class="key">.*?</p>', '', m, count=1, flags=re.S)
        m = re.sub(r'<details>.*?</details>', '', m, flags=re.S)
        subs = [text(x) for x in re.findall('<p class="sub">(.*?)</p>', m)]
        # chapters 3 and 4 are divided into our own parts only: a ಪ್ರಕರಣ can begin in the middle of one
        front, app = '-0' in f.stem, '-a' in f.stem
        sec = 'ಅನುಬಂಧಗಳು' if app else '' if front or f.stem[0] in '34' else next(x for x in subs if x.startswith('ಪ್ರಕರಣ')).split(' · ')[0]
        if f.stem.startswith('2-2'): sec = 'ಪ್ರಕರಣ 2: ರಾಗಾಂಗ ಮೊದಲಾದವುಗಳ ನಿರ್ಣಯ'
        part = next((x for x in subs if x.startswith('ಭಾಗ')), '')
        ch = 0 if front else int(f.stem[0])
        name = subs[0] if front or app else sec.split(':')[-1].strip() or CHAPTERS[ch - 1]
        show = name if front or app else part or 'ಪೂರ್ತಿ ಪ್ರಕರಣ'
        label = 'ರತ್ನಾಕರ' + ('' if front or app else f' {ch}') + f': {name}' + (f', {part}' if part else '')
        topics = [text(x) for x in re.findall('<h2[^>]*>(.*?)</h2>', m, re.S)]
        rows, k = [], [0]
        def number(mo):        # every paragraph gets an id, so that search can open it
            k[0] += 1; tag, attrs, body = mo[1], mo[2], mo[3]
            if 'id=' not in attrs: attrs += f' id="p{k[0]}"'
            t = text(body); i = re.search(r'id="([^"]+)"', attrs)[1]
            if len(t) > 12 and 'class="sub"' not in attrs: rows.append([i, t])
            return f'<{tag}{attrs}>{body}</{tag}>'
        m = re.sub(r'<(p|li)((?: [^>]*)?)>(.*?)</\1>', number, m, flags=re.S)
        parts.append(dict(id=f.stem, ch=ch, sec=sec, name=name, show=show, label=label, part=part, topics=topics, body=m, rows=rows))
    return parts, questions
