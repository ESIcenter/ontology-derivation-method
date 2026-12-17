# Deriving an ontology from fragmented frameworks: method, templates and scripts

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24919608.svg)](https://doi.org/10.5281/zenodo.24919608)

This repository contains the method used to develop [CODION](https://github.com/ESIcenter/codion-ontology), the Cognitive Operations, Disinformation and Influence Ontology, in a form that can be applied to other domains. It is meant for domains where knowledge is spread across many partial frameworks, standards and taxonomies, developed by different communities and mostly not machine-readable, and where a knowledge graph must connect what they describe separately.

The method answers one question for each part of the domain: should an existing resource be **reused**, should a new concept be **aligned** with an existing ontology, should a reused vocabulary be **extended**, or must a new concept be **created**? It makes each answer traceable to a documented comparison and to the questions the ontology must answer.

## The seven steps

![The seven steps of the method, with the template or script used at each step](docs/method-diagram.png)

The diagram is also available as SVG and in editable form (Graphviz `.dot`, Mermaid `.mmd`, draw.io `.drawio`) in `docs/`. The version in the CODION paper, which names the sections where each step is reported, is `examples/codion/Figure-1-method.png`.

| Step | What it does | Template | Output in the CODION paper |
|---|---|---|---|
| S1 Scope and competency questions | State what a knowledge graph built with the ontology must answer; derive the dimensions to compare | `competency-questions.csv` | Section 2.2, Appendix A |
| S2 Identify resources | Search scholarly databases and grey literature; apply inclusion criteria | `resources.csv` | Section 2.3 |
| S3 Characterise resources | Record each resource's form of representation, formality, machine readability, licence and scope | `resources.csv` | Section 3, Table 1 |
| S4 Coverage and overlap | Mark each resource's coverage of each dimension as primary (●), partial (○) or none (–); compute overlap | `coverage-matrix.csv` | Sections 4.1 and 4.2, Table 2, Figures 2 and 3 |
| S5 Relationships, alignment, gaps | Assess coverage of the relationships the questions need; align concepts as equivalent, broader or narrower, or conflicting | `relationships.csv`, `concept-alignment.csv` | Sections 4.3 and 4.4, Tables 3 and 4 |
| S6 Reuse decision | Decide reuse, align, extend or create for each dimension | `reuse-decisions.csv` | Section 4.5, Table 5 |
| S7 Model, formalise, evaluate | Build the ontology module by module (eXtreme Design); test it with a reasoner and with the competency questions | `scripts/cq_tests.py`, `scripts/module_connections.py` | Sections 5–8 |

The steps are iterative: evaluation in S7 may revise the competency questions or the modules.

### Decision rules (S6)

The rules follow the reuse scenarios of the NeOn methodology:

- **Reuse** when a maintained, machine-readable vocabulary covers the dimension at the granularity the competency questions need. Its terms are adopted as they are.
- **Align** when a formal ontology covers a broader or narrower concept. Define your own concept and relate it to the external one with subclass or subproperty axioms, in a separate alignment module.
- **Extend** when a reused vocabulary lacks subconcepts the questions need. Add them under it.
- **Create** when no resource covers the dimension formally. Define the concept, informed by the informal frameworks that address it.

### Coverage criteria (S4)

- **Primary (●):** the resource provides a principal conceptual, taxonomic or representational basis for the dimension.
- **Partial (○):** the resource addresses the dimension, but only for a narrower purpose or without enough detail for direct adoption.
- **None (–):** no substantive coverage.

## Scripts

All scripts need Python 3 with `rdflib`; `coverage_figures.py` also needs `matplotlib` and `numpy`.

```bash
# S4: coverage heat map and pairwise overlap from a coverage matrix
python3 scripts/coverage_figures.py templates/coverage-matrix.csv out/ --machine-readable "R2"

# S7: how the modules of an ontology connect (counts, CSV, Graphviz file)
python3 scripts/module_connections.py ontology.ttl https://example.org/onto#belongsToModule out/modules
neato -Tsvg out/modules.dot -o out/modules.svg

# S1 + S7: run the competency questions as tests
python3 scripts/cq_tests.py competency-questions.csv queries.rq ontology.ttl test-data.ttl
```

`module_connections.py` assumes that each top-level class carries an annotation naming its module. Use `--separate <namespace>` to count links to an aligned vocabulary separately; CODION does this for DISARM. `cq_tests.py` expects a queries file in which each query starts with a line `#### <CQ id> <title>`. It compares each query's row count with the `expected_result` column of the CSV.

## Example: CODION

`examples/codion/` contains the filled-in templates and figures for CODION, exactly as reported in the paper (the comparison of existing ontologies against the competency questions, `existing-ontologies-vs-cqs.csv`, is its Table 14). Running the scripts on them reproduces the paper's figures and counts:

```bash
python3 scripts/coverage_figures.py examples/codion/coverage-matrix.csv out/ --machine-readable "DISARM,ATT&CK,STIX 2.1"
```

The ontology, its tests, its worked example and its competency queries are in the [CODION repository](https://github.com/ESIcenter/codion-ontology).

## Citation

If you use the method, please cite the article: Tagarev, T.; Sharkov, G. "CODION: An OWL Ontology for Knowledge-Graph Representation of Disinformation Campaigns and Cognitive Warfare", *Informatics* (under review), and this repository (see `CITATION.cff`).

## Licence

The scripts are licensed under the MIT License; the templates, examples and documentation under CC BY 4.0. See `LICENSE`.
