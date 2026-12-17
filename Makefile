PYTHON ?= python3
TASKS := setup up down restart build logs migrate makemigrations superuser test test-backend \
         test-frontend test-simulation test-research test-infra lint format typecheck shell \
         backend frontend smoke e2e local e001-reference e001-audit e001-run e001-analyze \
         e001-verify e001-reproduce e001-wheels
.PHONY: $(TASKS)
$(TASKS):
	$(PYTHON) scripts/dev.py $@ $(if $(RUN_DIR),--run-dir "$(RUN_DIR)")
