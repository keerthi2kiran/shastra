# Shastra site (draft)

`python -X utf8 build.py` builds `docs/` (the real site, served by GitHub Pages) and `preview/` (the same pages for the private review page).
`python -X utf8 check.py` builds, then checks that no text was lost and that the numbers run on.

- `source/natyashastra/`: the text from the Natyashastra repo, as typed. Do not edit; put corrections in `fixes.py`.
- `chapters.py`: chapter names and topics.
- `changes.txt`: every correction made, written by the build.

## Sangita Ratnakara

`ratnakara.py` makes its pages from `source/ratnakara/`. To refresh after changes in the song repo:
run `python -B -X utf8 code/ratnakara/tools/web.py` there, copy `code/ratnakara/review/web/parts/*.html`
to `source/ratnakara/`, then `python -X utf8 build.py`. Scans and the reviewer's yellow question boxes are left out.
