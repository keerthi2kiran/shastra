'use strict';
const root = document.documentElement;
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
let size = +(store.get('size') || 1.3);
const setSize = () => root.style.setProperty('--size', size + 'rem');
setSize();
if (store.get('theme')) root.dataset.theme = store.get('theme');

let base = document.querySelector('.logo').getAttribute('href').replace('index.html', '');
// The review page swaps these two for its own.
const nav = { open: p => { location.href = base + p; }, link: id => location.href.split('#')[0] + '#' + id };

function say(t) {
  document.getElementById('said')?.remove();
  const d = document.createElement('div'); d.id = 'said'; d.role = 'status'; d.textContent = t;
  document.body.append(d); setTimeout(() => d.remove(), 1800);
}

document.addEventListener('click', e => {
  if (e.target.closest('#theme')) {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark'; store.set('theme', root.dataset.theme);
  }
  const s = e.target.closest('[data-size]');
  if (s) { size = Math.min(2.2, Math.max(1, +(size + s.dataset.size * .1).toFixed(1))); setSize(); store.set('size', size); }
  const n = e.target.closest('a.n');
  if (n) navigator.clipboard?.writeText(nav.link(n.parentElement.id)).then(() => say(n.title + ' ಕೊಂಡಿ ನಕಲಾಯಿತು'), () => {});
});

function shloka(v, ch) {           // the shloka asked for, or the first one after it
  const all = [...document.querySelectorAll('article .v[id]')];
  return all.find(p => parseInt(p.id.split('-').pop()) >= v);
}
document.addEventListener('submit', e => {
  const f = e.target; e.preventDefault();
  if (f.matches('.go')) return jump(f);
  if (f.matches('.find')) { const q = f.elements.q.value.trim(); if (!q) return; document.querySelector('main.search') ? find(q) : nav.open('search.html?q=' + encodeURIComponent(q)); }
});
// Jumping does not depend on the form being sent: phone number pads often have no Enter key.
function jump(f) {
  const input = f.elements.goto, v = parseInt(input.value.replace(/[೦-೯]/g, d => d.charCodeAt(0) - 0xce6));
  if (!v) { input.focus(); return; }
  const p = shloka(v);
  if (!p) { say('ಆ ಸಂಖ್ಯೆಯ ಶ್ಲೋಕ ಇಲ್ಲ'); return; }
  input.blur();
  if (nav.at) nav.at(p.id); else { location.hash = p.id; p.scrollIntoView(); }
}
document.addEventListener('click', e => { const b = e.target.closest('.go button'); if (b) jump(b.form); });
document.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches('#goto')) { e.preventDefault(); jump(e.target.form); } });

// Search. Kannada is matched as typed; English letters are matched loosely (murchana finds ಮೂರ್ಚ್ಛನಾ).
const C = {}; 'ಕಖ:k,ಗಘ:g,ಙಞಣನ:n,ಚಛ:c,ಜಝ:j,ಟಠತಥ:t,ಡಢದಧ:d,ಪಫ:p,ಬಭ:b,ಮ:m,ಯ:y,ರ:r,ಲಳ:l,ವ:v,ಶಷಸ:s,ಹ:h'.split(',').forEach(x => { const [a, b] = x.split(':'); for (const c of a) C[c] = b; });
const V = { 'ಅ': 'a', 'ಆ': 'a', 'ಇ': 'i', 'ಈ': 'i', 'ಉ': 'u', 'ಊ': 'u', 'ಋ': 'R', 'ಎ': 'e', 'ಏ': 'e', 'ಐ': 'ai', 'ಒ': 'o', 'ಓ': 'o', 'ಔ': 'au', 'ಾ': 'a', 'ಿ': 'i', 'ೀ': 'i', 'ು': 'u', 'ೂ': 'u', 'ೃ': 'R', 'ೄ': 'R', 'ೆ': 'e', 'ೇ': 'e', 'ೈ': 'ai', 'ೊ': 'o', 'ೋ': 'o', 'ೌ': 'au', 'ಂ': 'n', 'ಃ': 'h' };
function loose(t) {
  let s = ''; const at = [];
  const add = (x, i) => { for (const c of x) if (c !== s[s.length - 1]) { s += c; at.push(i); } };
  for (let i = 0; i < t.length; i++) {
    const c = t[i], d = t[i + 1];
    if (C[c]) { const m = c === 'ಮ' && d === '್' && (!C[t[i + 2]] || 'kgcjtdpbs'.includes(C[t[i + 2]])); add(m ? 'n' : C[c], i); if (!(d === '್' || (V[d] && d >= 'ಾ' && d <= 'ೌ'))) add('a', i); }
    else if (V[c]) add(V[c], i);
    else if (c === ' ') add(' ', i);
  }
  return [s, at];
}
function pattern(q) {
  const s = q.toLowerCase().replace(/aa/g, 'a').replace(/ee|ii/g, 'i').replace(/oo|uu/g, 'u').replace(/sh/g, 's').replace(/ch/g, 'c').replace(/([kgcjtdpb])h/g, '$1')
    .replace(/w/g, 'v').replace(/x/g, 'ks').replace(/z/g, 'j').replace(/f/g, 'p').replace(/[^a-z ]/g, '').replace(/(.)\1+/g, '$1').replace(/m(?=[kgcjtdpbs ])/g, 'n');
  return new RegExp(s.replace(/m$/, '[mn]').replace(/gn|gy/g, '(?:jn|gn)').replace(/r[iu]/g, m => `(?:${m}|R)`));
}
let book;
async function find(q) {
  const box = document.getElementById('hits'), count = document.getElementById('count'), f = document.querySelector('main .find');
  f.elements.q.value = q; box.textContent = '';
  const num = q.replace(/[೦-೯]/g, d => d.charCodeAt(0) - 0xce6).match(/^(\d+)[.:\-](\d+)$/);
  if (num) { nav.open(`natyashastra/${num[1]}.html#${num[2]}`); return; }
  count.textContent = 'ಹುಡುಕುತ್ತಿದೆ…';
  try { book ??= await (await fetch(base + 'search.json')).json(); } catch { count.textContent = 'ಹುಡುಕಲು ಆಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'; return; }
  const kn = /[\u0c80-\u0cff]/.test(q); let hits = [];
  const roughly = re => { for (const [c, v, t] of book.v) { const [s, at] = loose(t), m = s.match(re); if (m && m[0]) hits.push([c, v, t, at[m.index], (at[m.index + m[0].length] ?? t.length)]); } };
  if (kn) { for (const [c, v, t] of book.v) { const i = t.indexOf(q); if (i >= 0) hits.push([c, v, t, i, i + q.length]); }
    if (!hits.length) { const s = loose(q)[0].trim(); if (s) roughly(new RegExp(s.replace(/[^a-zR ]/g, ''))); } }
  else { const p = pattern(q); if (p.source !== '(?:)') roughly(p); }
  count.textContent = hits.length ? `${hits.length} ಕಡೆ ಸಿಕ್ಕಿದೆ` + (hits.length > 200 ? ', ಮೊದಲ 200 ಇಲ್ಲಿವೆ' : '') : 'ಸಿಗಲಿಲ್ಲ. ಪದದ ಒಂದು ಭಾಗವನ್ನು ಮಾತ್ರ ಬರೆದು ನೋಡಿ.';
  for (const [c, v, t, a, b0] of hits.slice(0, 200)) {
    const r = c[0] === 'r';
    let b = b0; while (/[\u0cbc-\u0ccd\u0c82\u0c83]/.test(t[b] || '')) b++;
    const l = document.createElement('a'), h = document.createElement('small'), m = document.createElement('mark');
    l.href = r ? `${base}ratnakara/${c.slice(1)}.html#${v}` : `${base}natyashastra/${c}.html#${v}`; h.textContent = r ? book.names[c] : `${c}.${v.replace('b', '')}  ${book.names[c]}`; m.textContent = t.slice(a, b);
    const from = t.length > 260 ? Math.max(0, t.lastIndexOf(' ', Math.max(0, a - 80))) : 0, to = t.length > 260 ? b + 120 : t.length;
    l.append(h, (from ? '… ' : '') + t.slice(from, a), m, t.slice(b, to) + (to < t.length ? ' …' : '')); box.append(l);
  }
}
const asked = new URLSearchParams(location.search).get('q');
if (asked && document.querySelector('main.search')) find(asked);
