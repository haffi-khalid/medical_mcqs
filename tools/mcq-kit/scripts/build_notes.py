"""Build <slug>/notes.html (high yield chapter notes) from tools/data/<slug>/notes/chNN.json.
Usage: python build_notes.py REPO SLUG "Title" KEY "Source line"
  e.g. python build_notes.py . obs "High Yield Notes for Obstetrics" obs_notes "Based on Obstetrics by Ten Teachers, 20th edition."
Each chNN.json: {"n": 1, "title": "...", "sections": [{"h": "...", "points": ["..."], "table": {"head": [...], "rows": [[...]]}}], "traps": ["..."]}
In text, **double asterisks** mark a key term. KEY only stores the last chapter opened (<KEY>_ch_v1).
"""
import sys, os, json, re, glob, html
REPO, SLUG, TITLE, KEY, SOURCE = sys.argv[1:6]
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fmt(s):
    s = html.escape(str(s), quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s).replace('**', '')

chs = [json.load(open(p, encoding='utf8')) for p in sorted(glob.glob(os.path.join(REPO, 'tools', 'data', SLUG, 'notes', 'ch*.json')))]
chs.sort(key=lambda c: c['n'])
body, toc, words = [], [], 0
for c in chs:
    o = [f'<section class="ch" id="ch{c["n"]}" data-n="{c["n"]}" data-t="{html.escape(c["title"])}"><div class="num">Chapter {c["n"]}</div><h2>{html.escape(c["title"])}</h2>']
    for s in c['sections']:
        o.append(f'<h3>{fmt(s["h"])}</h3>')
        if s.get('points'):
            o.append('<ul>' + ''.join(f'<li>{fmt(p)}</li>' for p in s['points']) + '</ul>')
            words += sum(len(p.split()) for p in s['points'])
        t = s.get('table')
        if t and t.get('rows'):
            o.append('<div class="tw"><table><thead><tr>' + ''.join(f'<th>{fmt(h)}</th>' for h in t['head']) + '</tr></thead><tbody>' +
                     ''.join('<tr>' + ''.join(f'<td>{fmt(x)}</td>' for x in r) + '</tr>' for r in t['rows']) + '</tbody></table></div>')
    if c.get('traps'):
        o.append('<div class="traps"><h3>Exam traps</h3><ul>' + ''.join(f'<li>{fmt(p)}</li>' for p in c['traps']) + '</ul></div>')
    o.append('</section>')
    body.append('\n'.join(o))
    toc.append(f'<a href="#ch{c["n"]}"><b>{c["n"]}</b><span>{html.escape(c["title"])}</span></a>')
tpl = open(os.path.join(KIT, 'templates', 'notes_template.html'), encoding='utf8').read()
intro = f'{len(chs)} chapters. Pick a chapter, or use Show all to read straight through. Green words are the facts most likely to be asked.'
out = (tpl.replace('__TITLE__', html.escape(TITLE)).replace('__KEY__', KEY).replace('__INTRO__', intro)
       .replace('__TOC__', ''.join(toc)).replace('__BODY__', '\n'.join(body)).replace('__SOURCE__', html.escape(SOURCE)))
assert '—' not in out and '–' not in out, 'em or en dash found'
os.makedirs(os.path.join(REPO, SLUG), exist_ok=True)
open(os.path.join(REPO, SLUG, 'notes.html'), 'w', encoding='utf8', newline='\n').write(out)
print(f'{len(chs)} chapters -> {SLUG}/notes.html')
