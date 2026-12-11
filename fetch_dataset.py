"""Refresh the bundled English Wikipedia corpus (network needed only here)."""
import argparse
import concurrent.futures
import json
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
API = "https://en.wikipedia.org/w/api.php"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"

def fetch(titles):
    query = urlencode(dict(action="query", prop="extracts|info", exintro=1, explaintext=1,
                           exlimit="max", redirects=1, format="json", formatversion=2,
                           titles="|".join(titles)))
    request = Request(f"{API}?{query}", headers={"User-Agent": "MiniSearchEngineCourseProject/1.0 (educational demo; read-only)"})
    with urlopen(request, timeout=28) as response:
        payload = json.load(response)
    pages = payload.get("query", {}).get("pages")
    if pages is None:
        raise RuntimeError(f"Wikipedia did not return pages: {payload.get('error', 'unknown error')}")
    return pages

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data/documents.jsonl")
    args = parser.parse_args()
    titles = [line.strip() for line in (ROOT / "data/titles.txt").read_text(encoding="utf-8").splitlines() if line.strip()]
    batches = [titles[i:i+12] for i in range(0, len(titles), 12)]
    pages = {}
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(fetch, batch): batch for batch in batches}
        for future in concurrent.futures.as_completed(futures):
            try:
                for page in future.result():
                    body = " ".join(page.get("extract", "").split())
                    if not page.get("missing") and page.get("ns") == 0 and len(body) >= 150:
                        pages[page["pageid"]] = (page, body)
            except Exception as exc:
                errors.append(str(exc))
    if len(pages) < 100:
        raise RuntimeError(f"Only received {len(pages)} articles; existing dataset kept. Errors: {errors}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as handle:
        for index, (page, body) in enumerate(sorted(pages.values(), key=lambda pair: pair[0]["title"].casefold()), 1):
            row = dict(id=f"W{index:04}", title=page["title"], text=body,
                       url="https://en.wikipedia.org/wiki/" + quote(page["title"].replace(" ", "_"), safe="()_-"),
                       page_id=page["pageid"], revision_id=page.get("lastrevid"), license=LICENSE)
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Saved {len(pages)} English Wikipedia article introductions to {args.output}.")
    if errors:
        print("Some batches failed:", errors)

if __name__ == "__main__":
    main()
