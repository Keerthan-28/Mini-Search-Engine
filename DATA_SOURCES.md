# Data sources and attribution

The bundled JSON Lines file contains 148 plain-text English Wikipedia article introductions on algorithms, data structures and search. The texts are by Wikipedia contributors. Each row records the title, original article URL, page ID, revision ID, and license URL. Follow the article URL (and its History tab) for contributor attribution. The recorded revision can also be inspected at `https://en.wikipedia.org/w/index.php?oldid=REVISION_ID`.

The introductions were selected from a curated list, extracted as plain text using [MediaWiki TextExtracts](https://www.mediawiki.org/wiki/Extension:TextExtracts), and whitespace was normalized. The article text in the corpus is provided under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), consistent with the [Wikimedia Terms of Use](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use). Wikipedia is not affiliated with this project.

`python fetch_dataset.py` rebuilds the corpus from the listed topics and may produce different numbers or rankings as articles change. To refresh without replacing the bundled snapshot, run `python fetch_dataset.py --output data/refreshed.jsonl` and pass `--data data/refreshed.jsonl` to the search engine.
