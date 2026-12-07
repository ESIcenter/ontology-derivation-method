"""Step S7: how the modules of an ontology connect.

Usage: python3 module_connections.py <ontology.ttl> <module-annotation-IRI> <out_prefix> [--separate <namespace>]

Each top-level class carries an annotation (for CODION: https://ontology.cogops.eu/codion#belongsToModule) whose value
starts with the module name; a subclass belongs to the module of its nearest annotated ancestor. An object property
counts once for a pair of modules when its domain is in one module and its range in the other; a property and its
inverse count once. Writes <out_prefix>.csv (pair counts), <out_prefix>.json and <out_prefix>.dot (Graphviz; render
with: neato -Tsvg <out_prefix>.dot -o modules.svg). With --separate, properties whose domain or range lies in that
namespace (for CODION, the DISARM alignment namespace) are counted separately, as links to that namespace.
"""
import sys, json, csv, collections, re
import rdflib
from rdflib.namespace import RDF, RDFS, OWL

args = sys.argv[1:]
sep = None
if '--separate' in args:
    i = args.index('--separate'); sep = args[i + 1]; del args[i:i + 2]
src, ann, out = args[:3]
g = rdflib.Graph(); g.parse(src)
A = rdflib.URIRef(ann)
key = lambda v: re.split(r'\s+[-–(]', str(v))[0].strip()          # "Module A - Information ..." -> "Module A"
mod = {s: key(o) for s, o in g.subject_objects(A)}
n = lambda x: str(x).split('#')[-1].split('/')[-1]


def module(c, d=0):
    if c in mod:
        return mod[c]
    if d > 30:
        return None
    for p in g.objects(c, RDFS.subClassOf):
        if isinstance(p, rdflib.URIRef):
            m = module(p, d + 1)
            if m:
                return m


pairs, within, open_, separate = collections.Counter(), collections.Counter(), [], collections.Counter()
seen = set()
for p in g.subjects(RDF.type, OWL.ObjectProperty):
    if sep and any(str(x).startswith(sep) for x in list(g.objects(p, RDFS.domain)) + list(g.objects(p, RDFS.range)) + [p]):
        for x in list(g.objects(p, RDFS.domain)) + list(g.objects(p, RDFS.range)):
            if not str(x).startswith(sep) and module(x):
                separate[module(x)] += 1
        continue
    inv = set(g.objects(p, OWL.inverseOf)) | set(g.subjects(OWL.inverseOf, p))
    if inv & seen:
        continue
    seen.add(p)
    ds = [module(d) for d in g.objects(p, RDFS.domain)]
    rs = [module(r) for r in g.objects(p, RDFS.range)]
    if not ds or not rs or None in ds + rs:
        open_.append(n(p)); continue
    for a in set(ds):
        for b in set(rs):
            if a == b:
                within[a] += 1
            else:
                pairs[tuple(sorted((a, b)))] += 1
mods = sorted(set(mod.values()))
with open(out + '.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['module_1', 'module_2', 'object_properties'])
    for (a, b), c in sorted(pairs.items()):
        w.writerow([a, b, c])
    for m in mods:
        w.writerow([m, m, within[m]])
json.dump({'modules': mods, 'pairs': {f'{a}|{b}': c for (a, b), c in pairs.items()}, 'within': within,
           'not_counted': open_, 'separate_namespace': sep, 'links_to_separate_namespace': separate, 'cross_total': sum(pairs.values()), 'within_total': sum(within.values())},
          open(out + '.json', 'w'), indent=1)
classes = collections.defaultdict(list)
for c, m in mod.items():
    classes[m].append(n(c))
mx = max(pairs.values() or [1])
dot = ['graph M { graph [overlap=false, splines=true, fontname="Calibri"]; '
       'node [shape=box, style="rounded,filled", fillcolor="#F7F9FC", color="#0F2D52", fontname="Calibri", fontsize=11];'
       ' edge [color="#9AA5B4", fontname="Calibri", fontsize=12, fontcolor="#0F2D52"];']
for m in mods:
    body = '<br/>'.join(sorted(classes[m]))
    dot.append(f'"{m}" [label=<<b>{m}</b> <font point-size="9">({within[m]} internal)</font><br/>'
               f'<font point-size="10">{body}</font>>];')
for (a, b), c in pairs.items():
    dot.append(f'"{a}" -- "{b}" [label="{c}", penwidth={1 + 6 * c / mx:.1f}];')
dot.append('}')
open(out + '.dot', 'w').write('\n'.join(dot))
print(f'{len(mods)} modules, {sum(pairs.values())} cross-module and {sum(within.values())} within-module properties; '
      f'{len(open_)} not counted (no domain or range in a module)')
