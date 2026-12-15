build-docs:
	uv run pdoc -d numpy -o html_docs ergaleiothiki

install:
	uv sync --all-extras
	uv run pre-commit install

re-install:
	rm -rf .venv
	$(MAKE) install

test:
	uv run pytest --cov ergaleiothiki --cov-report term-missing

update-precommits:
	uv run pre-commit autoupdate