"""Tag every final MCQ with the past paper years it appeared in.
Usage: python add_years.py WORK [LABELS.json]
  WORK        a subject work folder holding all_raw.json, clusters.json and final/<CH>.json
  LABELS.json optional {"source file name": "label"} for papers whose name has no year,
              e.g. {"ENT Compiled File 23.pdf": "Compiled file 2023", "ENT 2022.pdf": "2022"}
Each item gets "years": a sorted list of labels. Re-running is safe (it overwrites "years").
Nothing else in the item changes, so ids and saved progress are untouched.
"""
import sys, json, re, os, collections
W = sys.argv[1]
FILE = json.load(open(sys.argv[2], encoding='utf8')) if len(sys.argv) > 2 else {}
raw = {q['uid']: q for q in json.load(open(os.path.join(W, 'all_raw.json'), encoding='utf8'))}
mem = {c['cid']: c['members'] for c in json.load(open(os.path.join(W, 'clusters.json'), encoding='utf8'))}

def uids(cid):
    # Reviewers sometimes split a cluster: "C00209#U00786" names one raw question,
    # "C00441#S2" means a second item made from the whole cluster.
    base, _, rest = cid.partition('#')
    return [rest] if rest.startswith('U') else mem.get(base, [])

def label(q):
    # Only plausible exam years: "2006 items" in a paper name must not become a year.
    # A paper name listed in LABELS wins (e.g. "Batch 2015-16" in a name is not the exam year).
    if q.get('paper') in FILE: return FILE[q['paper']]
    y = sorted(set(re.findall(r'\b20[12]\d\b', q.get('paper') or '')))
    if y: return y[0]
    return FILE.get(q['source_file'], 'Year not shown')

tot, miss = collections.Counter(), 0
F = os.path.join(W, 'final')
for f in sorted(x for x in os.listdir(F) if x.count('.') == 1):  # skip <CH>.dropped.json
    p = os.path.join(F, f); items = json.load(open(p, encoding='utf8'))
    for it in items:
        ys = {label(raw[u]) for c in it.get('cids', []) for u in uids(c) if u in raw}
        if not ys: miss += 1; ys = {'Year not shown'}
        it['years'] = sorted(ys); tot.update(ys)
    json.dump(items, open(p, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('unresolved', miss, dict(sorted(tot.items())))
