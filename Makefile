.PHONY: install run test docker-build docker-run clean

install:
	pip install -r requirements.txt
	pip install -e .

run:
	python main.py --server --debug

run-prod:
	python main.py --server

test:
	python main.py --test

docker-build:
	docker build -t youtube-api-wrapper .

docker-run:
	docker-compose up -d

docker-stop:
	docker-compose down

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf data/cache/*
	rm -f logs/*.log

setup:
	mkdir -p data/cache logs
	pip install -r requirements.txt

update-clients:
	python scripts/update_clients.py

health-check:
	python scripts/health_check.py