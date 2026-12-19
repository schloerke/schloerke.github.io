.PHONY: help cv data html test data-prs data-packages data-other data-talks data-contributions parents serve

PORT ?= 8000
GITHUB_TOKEN ?= $(shell gh auth token 2>/dev/null)
export GITHUB_TOKEN

help: ## Show targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-19s %s\n", $$1, $$2}'

data: ## Rebuild data/ (ONLY="prs packages other talks contributions" for just some)
	uv run scripts/build_data.py $(ONLY)
	@$(MAKE) html

html: ## Write plain rows from data/ and cv/cv.json into index.html, for crawlers without JS
	uv run scripts/build_html.py

# one section each; skipped sections are read back from data/
data-prs: ## Rebuild merged PR counts (searches this year and last)
	@$(MAKE) data ONLY=prs
data-packages: ## Rebuild packages: downloads, roles, reviews, epics
	@$(MAKE) data ONLY=packages
data-other: ## Rebuild other repos (reads packages.json)
	@$(MAKE) data ONLY=other
data-talks: ## Rebuild talks, videos, and posts
	@$(MAKE) data ONLY=talks
data-contributions: ## Rebuild contribution calendars
	@$(MAKE) data ONLY=contributions

cv: ## Build the CV and one-page resume PDFs in cv/ from cv/cv.json and data/ (needs typst)
	typst compile --root . --ignore-system-fonts --font-path cv/fonts cv/cv.typ cv/cv_barret_schloerke.pdf
	typst compile --root . --ignore-system-fonts --font-path cv/fonts cv/resume.typ cv/resume_barret_schloerke.pdf

parents: ## Refresh parents/places.json from the shared Google Maps list
	uv run scripts/build_parents.py

test: ## Run the unit tests for scripts/build_data.py
	uv run python -m unittest discover -s scripts -p 'test_*.py'

serve: ## Preview the site at http://localhost:$PORT (default 8000)
	uv run scripts/serve.py $(PORT)
