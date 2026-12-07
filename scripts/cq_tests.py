"""Steps S1 and S7: run competency questions as tests.

Usage: python3 cq_tests.py <competency-questions.csv> <queries.rq> <data.ttl> [<more data or ontology files> ...]

queries.rq holds the SPARQL queries, each starting with a line "#### <CQ id> <title>". The CSV gives, for each CQ id, the
expected number of result rows in the column expected_result (for example "2 rows"). A CQ passes when its query returns
that number of rows on the merged data. Exit code 0 when all pass.
"""
import sys, csv, re, rdflib

cqcsv, qfile, *data = sys.argv[1:]
g = rdflib.Graph()
for f in data:
    g.parse(f)
exp = {}
for r in csv.DictReader(open(cqcsv, encoding='utf-8')):
    m = re.search(r'(\d+)', r.get('expected_result', '') or '')
    if m:
        exp[r['id'].strip()] = int(m.group(1))
fails = 0
for q in re.split(r'^#### ', open(qfile, encoding='utf-8').read(), flags=re.M)[1:]:
    head, body = q.split('\n', 1)
    cq = head.split()[0]
    k = len(list(g.query(body)))
    if cq in exp:
        ok = k == exp[cq]; fails += not ok
        print(('PASS  ' if ok else 'FAIL  ') + f'{cq}: {k} row(s), expected {exp[cq]}')
    else:
        print(f'INFO  {cq}: {k} row(s), no expected result given')
print(f'{fails} failed')
sys.exit(1 if fails else 0)
