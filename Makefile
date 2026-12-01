IMAGE ?= devops-status-api:local

install:
	pip install -r requirements-dev.txt

lint:
	flake8 app tests

test:
	pytest --cov=app --cov-report=term-missing

docker-build:
	docker build -t $(IMAGE) .

docker-run:
	docker run --rm -p 8000:8000 $(IMAGE)
