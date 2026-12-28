# -*- coding: utf-8 -*-
"""Every letter of the corrected text must be on the pages, in order; numbers must run without a break."""
import re, html
import build as B
bad = 0
for n, t in B.data.items():
    if not t: continue
    pg = B.pages[f'natyashastra/{n}.html']; art = pg.split('<article>')[1].split('</article>')[0]
    k = lambda s: re.sub(r'[^\u0c80-\u0cff]', '', s)
    a, b = k('\n'.join(t.split('\n')[1:])), k(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'title="[^"]*"', '', art))))
    i = a.find(b[:40]); 
    if a[i:] != b:
        j = next((j for j, (x, y) in enumerate(zip(a[i:], b)) if x != y), min(len(a)-i, len(b))); bad += 1
        print(n, 'TEXT differs', a[i+j-30:i+j+30], '|', b[j-30:j+30])
    print(n, 'left out at top:', a[:i]) if i > 75 else None
    ids = re.findall(r'<p class="v" id="([^"]+)"', art); p = 0
    for x in ids:
        v = int(x.rstrip('b').split('-')[0])
        if v != p + 1: print(f'{n}: {p} -> {x}')
        p = int(x.rstrip('b').split('-')[-1])
print('bad', bad)
