# -*- coding: utf-8 -*-
"""Sangita Ratnakara pages, from the parts made by code/ratnakara/tools/web.py in the song repo (copied to source/ratnakara/)."""
import html, re
from pathlib import Path
HERE = Path(__file__).parent
CHAPTERS = ['ಸ್ವರಗತಾಧ್ಯಾಯ', 'ರಾಗವಿವೇಕಾಧ್ಯಾಯ', 'ಪ್ರಕೀರ್ಣಕಾಧ್ಯಾಯ', 'ಪ್ರಬಂಧಾಧ್ಯಾಯ', 'ತಾಲಾಧ್ಯಾಯ', 'ವಾದ್ಯಾಧ್ಯಾಯ', 'ನರ್ತನಾಧ್ಯಾಯ']
text = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub('<.*?>', '', x.replace('<br>', ' ')))).strip()

def load():
    parts, questions = [], 0
    for f in sorted((HERE / 'source/ratnakara').glob('*.html')):
        m = f.read_text(encoding='utf-8'); m = m[m.index('<main>') + 6:m.index('</main>')]
        # for readers: no questions to the reviewer, no scans
        m, n = re.subn(r'<div class="q">.*?</div>', '', m, flags=re.S); questions += n
        m = re.sub(r'<p class="key">.*?</p>', '', m, count=1, flags=re.S)
        m = re.sub(r'<details>.*?</details>', '', m, flags=re.S)
        subs = [text(x) for x in re.findall('<p class="sub">(.*?)</p>', m)]
        # chapters 3 and 4 are divided into our own parts only: a ಪ್ರಕರಣ can begin in the middle of one
        sec = '' if f.stem[0] in '34' else next(x for x in subs if x.startswith('ಪ್ರಕರಣ')).split(' · ')[0]
        if f.stem.startswith('2-2'): sec = 'ಪ್ರಕರಣ 2: ರಾಗಾಂಗ ಮೊದಲಾದವುಗಳ ನಿರ್ಣಯ'
        part = next((x for x in subs if x.startswith('ಭಾಗ')), '')
        topics = [text(x) for x in re.findall('<h2[^>]*>(.*?)</h2>', m, re.S)]
        rows, k = [], [0]
        def number(mo):        # every paragraph gets an id, so that search can open it
            k[0] += 1; tag, attrs, body = mo[1], mo[2], mo[3]
            if 'id=' not in attrs: attrs += f' id="p{k[0]}"'
            t = text(body); i = re.search(r'id="([^"]+)"', attrs)[1]
            if len(t) > 12 and 'class="sub"' not in attrs: rows.append([i, t])
            return f'<{tag}{attrs}>{body}</{tag}>'
        m = re.sub(r'<(p|li)((?: [^>]*)?)>(.*?)</\1>', number, m, flags=re.S)
        parts.append(dict(id=f.stem, ch=int(f.stem[0]), sec=sec, name=sec.split(':')[-1].strip() or CHAPTERS[int(f.stem[0]) - 1], part=part, topics=topics, body=m, rows=rows))
    return parts, questions
