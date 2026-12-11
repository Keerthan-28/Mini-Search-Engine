# Mini Search Engine

A small Python search engine that compares **keyword matching** and **TF-IDF with cosine similarity** on the same queries. It searches 148 English Wikipedia article introductions about data structures, algorithms, and information retrieval.

- **No third-party Python packages.** Requires Python 3.10 or later.
- **Works offline.** The dataset is included; internet access is only needed to refresh it.
- **DSA I / DSA II:** Hash maps, inverted indexes, frequency counting, sorting, and time complexity.

## Quick start

After cloning the repository or extracting the release ZIP, open a terminal in the folder containing `search_engine.py`.

```sh
python search_engine.py
```

At the `Search>` prompt, enter `shortest path weighted graph`. Type `:quit` to exit. If Windows does not recognize `python`, use `py -3`. On macOS or Linux, use `python3` if needed.

Run one query, benchmark both models, or run the tests:

```sh
python search_engine.py --query "shortest path weighted graph" --top 3
python search_engine.py --benchmark --output results/my_benchmark.csv
python -m unittest -v
```

## How it works

1. **Index the articles:** Tokenize titles and introductions, then build a hash map from each term to its document IDs and in-document counts.
2. **Find candidates:** Look up the query words in the index. An article is a candidate if it contains at least one indexed query word.
3. **Rank twice:** Keyword matching counts distinct matching query words. TF-IDF gives more weight to less common words and uses cosine similarity to account for vector length.
4. **Show the top hits:** Both methods score the same candidates. Equal scores are broken by document ID.

## Example result

Query: `shortest path weighted graph`. Both models found **35 candidates** and read **60 postings**.

| Rank | Keyword matching | TF-IDF |
| --- | --- | --- |
| 1 | A* search algorithm | Shortest path problem |
| 2 | Bellman–Ford algorithm | A* search algorithm |
| 3 | Dijkstra's algorithm | Dijkstra's algorithm |

The **Shortest path problem** article moved from fourth to first under TF-IDF. This illustrates how the scoring rules change the order; without human relevance labels, it does not establish which model is generally more accurate.

## Benchmark and tests

The benchmark runs eight queries on the same corpus and index, alternating model order. It reports median and p95 query latency, candidate count, postings read, and the top titles. It excludes index construction and printing. See the [recorded benchmark](results/benchmark_results.csv) and [project report](REPORT.md) for measured results, formulas, and complexity. GitHub Actions runs the unit tests and a benchmark smoke test on pushes and pull requests.

## Repository layout

| Path | Purpose |
| --- | --- |
| `search_engine.py` | Index, ranking, command-line search, and benchmark |
| `data/documents.jsonl` | Bundled article introductions and per-article attribution |
| `data/queries.json` | Eight benchmark queries |
| `fetch_dataset.py` | Optional Wikipedia refresh using `data/titles.txt` |
| `test_search_engine.py` | Unit tests, including a hand-calculated TF-IDF score |
| `results/` | A recorded benchmark and example search output |
| `REPORT.md` | Project write-up and result interpretation |

## Licenses

The project code is [MIT-licensed](LICENSE). The bundled Wikipedia text is separately licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See [data sources and attribution](DATA_SOURCES.md) for how to find contributors and article revisions.
