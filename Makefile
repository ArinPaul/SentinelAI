PYTHON := python

.PHONY: help install lint format format-check test-spark check notebook

help:
	@echo "SentinelAI Development Commands"
	@echo "--------------------------------"
	@echo "make install       Install dependencies"
	@echo "make lint          Check code quality"
	@echo "make format        Format Python code"
	@echo "make format-check  Check Python formatting"
	@echo "make test-spark    Validate Spark environment"
	@echo "make check         Run all current checks"
	@echo "make notebook      Launch JupyterLab"

install:
	$(PYTHON) -m pip install -r requirements/dev.txt
	$(PYTHON) -m pip install -e .

lint:
	$(PYTHON) -m ruff check src scripts tests

format:
	$(PYTHON) -m ruff format src scripts tests

format-check:
	$(PYTHON) -m ruff format --check src scripts tests

test-spark:
	$(PYTHON) scripts/test_spark.py

check: lint format-check test-unit test-spark

notebook:
	$(PYTHON) -m jupyter lab

.PHONY: test-unit coverage download-rcaeval

test-unit:
	$(PYTHON) -m pytest tests/unit/ -v

coverage:
	$(PYTHON) -m pytest tests/unit/ \
		--cov=sentinelai.ingestion \
		--cov-report=term-missing \
		--cov-fail-under=90

download-rcaeval:
	$(PYTHON) scripts/prepare_rcaeval.py