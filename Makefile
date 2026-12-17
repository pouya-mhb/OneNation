PYTHON ?= python3
TASKS := setup up down restart build logs migrate makemigrations superuser test test-backend \
         test-frontend test-simulation test-research test-infra lint format typecheck shell \
         backend frontend smoke e2e local
.PHONY: $(TASKS)
$(TASKS):
	$(PYTHON) scripts/dev.py $@
