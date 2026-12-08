.PHONY: crawl crawl-cmu crawl-stanford corpus site serve

# Local crawl. Everything lands in raw/, which is git-ignored and never shipped.
crawl: crawl-cmu crawl-stanford

crawl-cmu:
	mkdir -p raw/slides
	curl -sL https://www.cmu-agents.com/ -o raw/index.html
	curl -sL "https://www.cmu-agents.com$$(grep -oE '/assets/[^"]+\.js' raw/index.html)" -o raw/app.js
	grep -oE 'https?://[^"'"'"' )\\`]+' raw/app.js | sort -u > raw/urls.txt
	python3 -I pipeline/extract.py raw/app.js Wi raw/schedule.json
	python3 -I -c "import json;[print(l['slides']['url']) for l in json.load(open('raw/schedule.json')) if l.get('slides')]" | \
	  while read u; do curl -sfL "https://www.cmu-agents.com$$u" -o "raw/slides/$$(basename $$u)"; done
	uv run --quiet --with pymupdf python -I pipeline/pdftext.py raw/slides raw/slides_text.json
	python3 -I pipeline/arxiv_meta.py

crawl-stanford:
	mkdir -p raw/stanford/slides
	curl -sL https://cs329z.stanford.edu/ -o raw/stanford/index.html
	python3 -I pipeline/extract_stanford.py raw/stanford/index.html raw/stanford/schedule.json
	python3 -I pipeline/crawl_stanford.py
	uv run --quiet --with pymupdf python -I pipeline/pdftext.py raw/stanford/slides raw/stanford/slides_text.json

corpus:
	python3 -I pipeline/build_corpus.py

site:
	python3 -I pipeline/build_site.py

PORT ?= 8817
serve:
	@lsof -nP -iTCP:$(PORT) -sTCP:LISTEN >/dev/null 2>&1 && echo "端口 $(PORT) 已经在运行，直接打开 http://localhost:$(PORT) 即可（想换端口：make serve PORT=8818）" && exit 0; \
	echo "已启动，打开 http://localhost:$(PORT) ，按 Ctrl+C 停止"; python3 -m http.server $(PORT) --directory site
