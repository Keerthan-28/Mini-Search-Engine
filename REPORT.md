# Mini Search Engine: Project Report

## Aim

Build a search engine for at least 100 text documents and compare simple keyword matching with TF-IDF ranking on identical queries. Use a hash-map inverted index so query processing visits matching term lists instead of scanning every document.

## How document ranking works

Search systems first find candidate documents containing query terms, then order the candidates by their relevance score. This project isolates two scoring rules. Production systems can use extra signals, such as phrase proximity and links; this project does not implement those.

## Working flow

1. **Load the corpus.** Read each English Wikipedia introduction and assign it a document ID.
2. **Normalize text.** Lowercase the article title and introduction, split into alphanumeric tokens, and remove common stop words.
3. **Build the inverted index.** Store a hash map from each term to another hash map containing each matching document ID and its term count. For example, `heap -> {"W0014": 3, "W0059": 5}`.
4. **Precompute statistics.** Use the number of documents in each postings map to calculate inverse document frequency. Compute each document's TF-IDF vector length once.
5. **Process the query.** Apply the same tokenizer to the query. Look up only terms in the index. Use the union of the associated postings as candidates (OR matching).
6. **Score both ways.** Count distinct matched query terms for the keyword model. Compute cosine similarity using TF-IDF weights for the second model.
7. **Return and compare.** Sort descending by score, break exact ties by document ID, and show the top results. The benchmark uses identical queries, candidates, and result limits for both methods.

## Ranking models

**Keyword model.** Score = the number of distinct query terms present in the candidate document. If a document matches three of four query words, its score is 3 regardless of how often those words occur. This makes the baseline fast but gives all query words equal importance.

**TF-IDF model.** For term count `c > 0`, use `TF(c) = 1 + ln(c)`. If `N` is the corpus size and `df(t)` is the number of documents containing term `t`, use `IDF(t) = 1 + ln((N + 1)/(df(t) + 1))`. The TF-IDF term weight is `TF × IDF`. Both query and candidate document use these weights. The final score is `dot(query, document) / (length(query) × length(document))`. Terms absent from the index are omitted from the query vector. Scores are comparable **within** a model for a query, not across models.

For example, when two articles both match all four words in “stable sorting merge sort,” keyword matching gives them equal scores. TF-IDF can still rank them differently because their term counts and vector lengths differ.

## DSA and time complexity

| Operation | Bound | Data structure |
|---|---|---|
| Build and compute weights | O(T + P) expected | Hash maps and frequency counting |
| Store the search index | O(V + P + N) | Vocabulary, postings and document norms; original text stored separately |
| Process a query | O(L + Pq + C log C) expected | Query tokens, postings, score map and full candidate sort |

`T` is the number of indexed token occurrences, `P` is the total number of term-document postings, `V` is the vocabulary size, and `N` is the number of documents. At query time, `L` is the query length (including tokenization cost), `Pq` is the sum of the selected term posting lengths, and `C` is the number of candidate documents. Dictionary access is expected constant time. Returning only five results does not avoid sorting the full candidate list in this implementation. A size-k heap could reduce the ranking step to O(C log k) for a larger corpus.

## Measured experiment

I ran both models on the same eight queries over the bundled 148-document corpus. Each model was warmed up and measured 101 times per query, with model order alternated. Timings include query tokenization, lookup, scoring and sorting, but exclude index construction, printing and file I/O. The CSV contains candidate counts, postings read, median timing, p95 timing and the top five titles. Timings are from one run and will vary across machines.

| Query | Keyword #1 | TF-IDF #1 | Candidates | Median keyword / TF-IDF (µs) |
|---|---|---|---:|---:|
| hash table collision resolution | Linear probing | Perfect hash function | 24 | 6.88 / 11.08 |
| binary search sorted array | Binary search | Binary search | 77 | 18.55 / 28.69 |
| shortest path weighted graph | A* search algorithm | Shortest path problem | 35 | 8.92 / 14.36 |
| breadth first search traversal | A* search algorithm | Graph traversal | 70 | 16.43 / 24.59 |
| stable sorting merge sort | Insertion sort | Merge sort | 25 | 7.33 / 12.29 |
| dynamic programming knapsack | Backtracking | Knapsack problem | 32 | 7.52 / 11.28 |
| inverted index document ranking | Inverted index | Inverted index | 14 | 4.25 / 6.83 |
| tf idf cosine similarity | Cosine similarity | Cosine similarity | 5 | 2.75 / 4.14 |

### What changed

- **Same candidates, different order.** For each query, both models visited the same postings. Any ranking difference was therefore caused by the scoring rule, not a different candidate pool.
- **TF-IDF helped on some specific queries.** For “dynamic programming knapsack,” it put *Knapsack problem* first; the keyword model did not put it in the top five. For “stable sorting merge sort,” it moved *Merge sort* from second to first.
- **TF-IDF did not always put the most direct title first.** For “breadth first search traversal,” it moved *Breadth-first search* from third to second, but still put *Graph traversal* first. For “hash table collision resolution,” *Perfect hash function* ranked first with TF-IDF even though *Hash collision* is a more direct title for someone looking up collisions.
- **Keyword was faster in this run.** Its median was lower on all eight queries because it counted matches without calculating normalized weights. This is a query-level comparison, not a measurement of universal relevance or accuracy.

## Verification and limitations

Eight automated tests cover normalization, posting counts, inverse document frequency, a hand-calculated cosine score, deterministic ranking, top-k behavior, empty and unknown queries, and the minimum corpus size. The CLI and benchmark were also exercised on the bundled corpus.

This project uses introductions rather than full articles, has no phrase or synonym matching, and uses no human relevance labels. The examples show when ranking changed; they do not establish an overall accuracy score.

## Conclusion

A hash-map inverted index avoids scanning the whole corpus for each query. Keyword overlap is a simple and fast baseline. TF-IDF changes the ranking using term importance and normalization, which helped bring some target articles to the top at a small extra query cost on this dataset.
