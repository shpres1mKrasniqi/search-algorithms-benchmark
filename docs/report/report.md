# Linear Search vs. Binary Search: A Benchmark on Synthetic and Knowledge Graph Data

**Course:** Advanced Programming / Data Structures and Algorithms
**Authors:** Shpresim Krasniqi, Fjolla Nebihi
**Status:** DRAFT. Check the names, add references and read it through before submitting.

## 1. Goal

The project implements two searching algorithms, linear search and binary search,
and compares them with a reproducible benchmark. We do not only rely on theory
(O(n) versus O(log n)). We measure how many comparisons each algorithm needs and
how much time it takes, first on synthetic lists and then on real data: names of
people, places and organizations extracted from news articles with a Hugging Face
model and stored in a Stardog knowledge graph.

## 2. The algorithms

| | Linear search | Binary search |
|---|---|---|
| Input must be sorted | No | Yes |
| Idea | Check elements from left to right | Repeatedly halve the search interval |
| Worst case | O(n) | O(log n) |
| Extra space | O(1) | O(1) |

Both functions return `(index, comparisons)`. The index is `-1` when the target is
not found, and exactly one comparison is counted per loop iteration. Counting
comparisons gives a measurement that does not depend on the computer or on timing
noise. Both functions can print every step (`verbose=True`), which is used in the
demo and in the interactive visualization.

## 3. Data

**Synthetic data.** The list `0, 1, ..., n-1` for n = 1,000 / 5,000 / 10,000 /
50,000 / 100,000 / 500,000 / 1,000,000. It is already sorted.

**Real data (knowledge graph).**

1. *Source:* the public AG News dataset from Hugging Face (2,000 articles).
2. *Named Entity Recognition:* the pretrained model `dslim/bert-base-NER` finds
   people (PER), organizations (ORG) and locations (LOC). No model is trained.
   Entities with a confidence below 0.90, very short names, and names that do not
   start with a letter or digit are dropped. This gave 2,147 unique (name, type)
   pairs and 2,126 unique names.
3. *Knowledge graph:* every entity becomes RDF triples (subject, predicate, object)
   and is loaded into Stardog Cloud: one triple for its type and one for its name,
   for example `ex:Reuters rdf:type ex:Organization` and
   `ex:Reuters rdfs:label "Reuters"`. The database holds 4,273 triples.
4. *Export:* one SPARQL query reads all labels back (`SELECT DISTINCT ?label WHERE
   { ?e rdfs:label ?label }`) and writes them to `data/entities.csv`.
5. *Benchmark input:* the names are sorted alphabetically. Sizes 500, 1,000 and
   2,000 are random samples with a fixed seed. Size 5,000 is skipped because only
   2,126 names exist.

Credentials are never stored in the code or in Git. They are read from a local
`.env` file.

## 4. Benchmark method

- **Worst case:** the target is never in the list, so linear search checks every
  element and binary search needs the maximum number of halvings.
- **Timing:** `time.perf_counter()`; the search is repeated in a loop to get a
  measurable time, the measurement is done five times and the **median** is stored.
- **Comparisons** are counted separately from time.
- **Stardog query time is not included.** The benchmark only reads `data/entities.csv`.
- **Output:** `results/benchmark.csv` with the columns
  `dataset, algorithm, n, time_ms, comparisons`.

## 5. Results

### Synthetic data

| n | Linear comparisons | Binary comparisons | Linear time (ms) | Binary time (ms) |
|---:|---:|---:|---:|---:|
| 1,000 | 1,000 | 10 | 0.041 | 0.0010 |
| 5,000 | 5,000 | 13 | 0.204 | 0.0012 |
| 10,000 | 10,000 | 14 | 0.485 | 0.0013 |
| 50,000 | 50,000 | 16 | 2.05 | 0.0014 |
| 100,000 | 100,000 | 17 | 4.08 | 0.0015 |
| 500,000 | 500,000 | 19 | 20.4 | 0.0017 |
| 1,000,000 | 1,000,000 | 20 | 40.3 | 0.0018 |

### Knowledge graph data (entity names)

| n | Linear comparisons | Binary comparisons | Linear time (ms) | Binary time (ms) |
|---:|---:|---:|---:|---:|
| 500 | 500 | 9 | 0.0193 | 0.00092 |
| 1,000 | 1,000 | 10 | 0.0395 | 0.00099 |
| 2,000 | 2,000 | 11 | 0.0799 | 0.0011 |

The plots are in `results/time_vs_n.png` (regular and log-log scale) and
`results/comparisons_vs_n.png` (with the reference curves n and log2(n)).

## 6. Discussion

- **Theory and measurement agree.** Linear search needs exactly n comparisons in
  the worst case. Binary search needs about log2(n): 20 for one million elements.
- **The gap grows with the data.** At one million elements binary search is about
  22,800 times faster (40.3 ms against 0.0018 ms). On the real list of 2,000 names
  it is about 70 times faster.
- **Linear time grows in a straight line, binary time stays almost flat.** The
  small increase in binary time comes from the extra steps and from cache effects.
- **Binary search needs sorted data.** Sorting costs O(n log n) once. It pays off
  when many searches are made on the same list, but not for a single search.
- **Limits of the study.** The real list has only 2,126 names, so the biggest
  real-data gap is smaller than the synthetic one. Times at this scale are tiny
  and depend on the computer; the comparison counts are the more reliable result.
  Only the worst case was measured.

## 7. Engineering practices

- 43 automated tests (pytest) for the algorithms, the NER helpers, the plots, the
  visualization data and the Stardog triple builders. None needs internet access.
- Credentials in `.env` (ignored by Git), with `.env.example` as a template.
- Pinned dependency versions in `requirements.txt` and a `pyproject.toml` with
  console commands (`search-demo`, `search-benchmark`, `search-kg`, `search-plots`,
  `search-app`).
- Work split into task branches, pull requests with review, and Jira tickets.
- A small Streamlit page (`search-app`) animates both algorithms step by step and
  shows a live timing.

## 8. Conclusion

Binary search is far more efficient than linear search as the data grows, and the
measurements match the theory. Its price is that the data must be sorted. Possible
next steps are a larger entity list (more articles), comparing with hash-based
lookup, and measuring the average case as well as the worst case.

## 9. How to reproduce

```
python -m pip install -r requirements.txt
python -m pip install -e ".[demo]"
copy .env.example .env      (then fill in the Stardog values)
pytest
search-kg                   (NUM_ARTICLES=2000 for the full list)
search-benchmark
search-plots
search-app
```

## References

- AG News dataset on Hugging Face: `fancyzhx/ag_news`.
- Model `dslim/bert-base-NER` on Hugging Face.
- Stardog documentation (SPARQL, RDF, Stardog Cloud).
- Add the course book or lecture notes you used for the complexity analysis.
