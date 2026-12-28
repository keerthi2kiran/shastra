'use strict';
// Only for the private review page: opens the site's pages inside one page. Not part of the real site.
base = '';
let here = 'index.html', lastQ = '';
const nameOf = (p, id) => p.startsWith('ratnakara/') ? (p.endsWith('index.html') ? 'ratna' : 'r' + p.slice(10, -5) + (id ? '--' + id : '')) : p === 'index.html' ? 'home' : p === 'search.html' ? 'find' : p === 'natyashastra/index.html' ? 'natya' : 'n' + p.match(/(\d+)\.html/)[1] + (id ? '-' + id : '');
const pathOf = h => { const r = h.match(/^r(\d-.+?)(?:--(.+))?$/); if (r) return [`ratnakara/${r[1]}.html`, r[2]]; if (h === 'ratna') return ['ratnakara/index.html']; const m = h.match(/^n(\d+)(?:-(.+))?$/); return m ? [`natyashastra/${m[1]}.html`, m[2]] : [{ natya: 'natyashastra/index.html', find: 'search.html' }[h] || 'index.html']; };
function mark(id) {
  document.querySelector('.here')?.classList.remove('here');
  let p = id && (document.getElementById(id) || shloka(parseInt(id)));
  if (p) { p.classList.add('here'); p.scrollIntoView(); }
  return p;
}
async function show(path, id, q) {
  if (path !== here) {
    const r = await fetch(path); if (!r.ok) { say('ಈ ಅಧ್ಯಾಯ ಇನ್ನೂ ಇಲ್ಲ'); return; }
    const d = new DOMParser().parseFromString(await r.text(), 'text/html');
    d.querySelectorAll('a[href]').forEach(a => { const u = new URL(a.getAttribute('href'), 'https://x/' + path); a.dataset.to = u.pathname.slice(1) + u.hash; a.setAttribute('href', '#' + nameOf(u.pathname.slice(1), u.hash.slice(1))); });
    document.querySelector('main').replaceWith(d.querySelector('main')); document.title = d.title; here = path;
    scrollTo(0, 0);
  }
  if (q) lastQ = q; else if (path === 'search.html') q = lastQ;
  mark(id); if (q) find(q);
}
nav.open = p => { const u = new URL(p, 'https://x/'); const path = u.pathname.slice(1), q = u.searchParams.get('q'); history.pushState(null, '', '#' + nameOf(path, u.hash.slice(1))); show(path, u.hash.slice(1), q); };
nav.link = id => location.href.split('#')[0] + '#' + nameOf(here, id);
nav.at = id => nav.open(here + '#' + id);
document.addEventListener('click', e => {
  const a = e.target.closest('a[href]'); if (!a || a.origin !== location.origin && !a.dataset.to) return;
  e.preventDefault();
  nav.open(a.dataset.to || new URL(a.getAttribute('href'), 'https://x/').href.slice(10));
});
const route = () => show(...pathOf(location.hash.slice(1)));
addEventListener('hashchange', route); addEventListener('popstate', route);
if (location.hash) route();
