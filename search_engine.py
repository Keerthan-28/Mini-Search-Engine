"""Mini Search Engine: a standard-library-only inverted-index demonstration."""
import argparse
import csv
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent
WORDS = re.compile(r"[a-z0-9]+")
STOP = set("a an and are as at be been by for from had has have he her his how i in is it its of on or she that the their them they this to was were what when where which who will with you".split())

def tokenize(text):
    return [word for word in WORDS.findall(text.lower()) if word not in STOP]

def load_documents(path):
    with Path(path).open(encoding="utf-8") as handle:
        docs = [json.loads(line) for line in handle if line.strip()]
    if not docs or len({doc["id"] for doc in docs}) != len(docs):
        raise ValueError("Dataset must contain documents with unique IDs.")
    return docs

class SearchEngine:
    def __init__(self, documents):
        self.docs = {doc["id"]: doc for doc in documents}
        self.postings = defaultdict(dict)
        self.norm = {}
        squared_norms = defaultdict(float)
        for doc in documents:
            for term, count in Counter(tokenize(doc["title"] + " " + doc["text"])).items():
                self.postings[term][doc["id"]] = count
        self.idf = {term: 1 + math.log((len(self.docs) + 1) / (len(posting) + 1))
                    for term, posting in self.postings.items()}
        for term, posting in self.postings.items():
            for doc_id, count in posting.items():
                squared_norms[doc_id] += self._weight(count, self.idf[term]) ** 2
        self.norm = {doc_id: math.sqrt(value) for doc_id, value in squared_norms.items()}

    @staticmethod
    def _weight(count, idf):
        return (1 + math.log(count)) * idf

    def search(self, query, model="tfidf", k=5):
        if model not in {"keyword", "tfidf"} or k < 1:
            raise ValueError("Choose keyword or tfidf and use a positive result limit.")
        counts = Counter(tokenize(query))
        terms = [term for term in counts if term in self.idf]
        scores = defaultdict(float)
        weights = {term: self._weight(counts[term], self.idf[term]) for term in terms} if model == "tfidf" else {}
        visited = 0
        for term in terms:
            for doc_id, count in self.postings[term].items():
                visited += 1
                if model == "keyword":
                    scores[doc_id] += 1
                else:
                    scores[doc_id] += weights[term] * self._weight(count, self.idf[term])
        if weights:
            query_norm = math.sqrt(sum(w * w for w in weights.values()))
            scores = {doc_id: dot / (query_norm * self.norm[doc_id]) for doc_id, dot in scores.items()}
        ranked = sorted(scores.items(), key=lambda entry: (-entry[1], entry[0]))[:k]
        return ranked, len(scores), visited

def benchmark(engine, queries, repeats, k):
    rows = []
    for query in queries:
        times = {"keyword": [], "tfidf": []}
        for model in times:  # Warm up both paths.
            engine.search(query, model, k)
        for run in range(repeats):
            order = ("keyword", "tfidf") if run % 2 == 0 else ("tfidf", "keyword")
            for model in order:
                start = perf_counter_ns()
                engine.search(query, model, k)
                times[model].append((perf_counter_ns() - start) / 1_000)
        for model, durations in times.items():
            hits, candidates, visited = engine.search(query, model, k)
            rows.append(dict(query=query, model=model, candidates=candidates, postings=visited,
                             median_us=round(statistics.median(durations), 2),
                             p95_us=round(sorted(durations)[math.ceil(0.95 * len(durations)) - 1], 2),
                             top_titles=" | ".join(engine.docs[doc_id]["title"] for doc_id, _ in hits)))
    return rows

def print_results(engine, query, model, k):
    hits, candidates, visited = engine.search(query, model, k)
    print(f"\n{model.upper()} | {candidates} matching documents | {visited} postings read")
    if not hits:
        print("No matching documents.")
    for rank, (doc_id, score) in enumerate(hits, 1):
        doc = engine.docs[doc_id]
        excerpt = " ".join(doc["text"].split())
        print(f"{rank}. {doc['title']}  (score {score:.4f})")
        print(f"   {excerpt[:140]}{'...' if len(excerpt) > 140 else ''}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    run = parser.add_mutually_exclusive_group()
    run.add_argument("--query", help="Run both models on one query and exit.")
    run.add_argument("--benchmark", action="store_true", help="Compare both models on the bundled queries.")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "documents.jsonl")
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=101)
    parser.add_argument("--output", type=Path, default=Path("benchmark_results.csv"))
    args = parser.parse_args()
    if args.top < 1 or args.repeats < 1:
        parser.error("--top and --repeats must be positive.")
    try:
        docs = load_documents(args.data)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    start = perf_counter_ns()
    engine = SearchEngine(docs)
    print(f"Indexed {len(docs)} documents and {len(engine.postings)} terms in {(perf_counter_ns() - start)/1e6:.2f} ms.")
    if args.benchmark:
        queries = json.loads((ROOT / "data" / "queries.json").read_text(encoding="utf-8"))
        rows = benchmark(engine, queries, args.repeats, args.top)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        for row in rows:
            print(f"{row['query']:<34} {row['model']:<8} candidates={row['candidates']:>3} "
                  f"median={row['median_us']:>7.2f} us  {row['top_titles']}")
        print(f"\nSaved {args.output}")
    elif args.query is not None:
        for model in ("keyword", "tfidf"):
            print_results(engine, args.query, model, args.top)
    else:
        print("Enter a query to compare both models. Type :quit to exit.")
        while True:
            try:
                query = input("\nSearch> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if query == ":quit":
                return
            if query:
                for model in ("keyword", "tfidf"):
                    print_results(engine, query, model, args.top)

if __name__ == "__main__":
    main()
