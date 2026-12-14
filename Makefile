.PHONY: setup seed test build clean

setup:
	cd backend && python3 -m venv .venv
	cd backend && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt
	cd frontend && npm install

seed:
	cd backend && .venv/bin/python -m app.seed

test:
	cd backend && .venv/bin/pytest
	cd frontend && npm run build

build:
	cd frontend && npm run build

clean:
	rm -rf frontend/.next backend/data/lumira.db
	rm -f .lumira.pid .lumira-api.log .lumira-web.log
