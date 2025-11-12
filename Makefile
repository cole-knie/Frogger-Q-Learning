.PHONY: setup run train train_render ai clean

VENV_DIR = venv
PYTHON = $(VENV_DIR)/bin/python3
PIP = $(VENV_DIR)/bin/pip

# Optional parameters with defaults
episodes ?= 12000
levels ?= 4

setup:
	@echo "Creating virtual environment..."
	python3 -m venv $(VENV_DIR)
	@echo "Installing dependencies..."
	$(PIP) install -r requirements.txt
	@echo ""
	@echo "Setup complete! Virtual environment created in ./venv"

run:
	$(PYTHON) main.py --mode keyboard --render

train:
	$(PYTHON) main.py --mode train --episodes_per_level $(episodes) --levels $(levels)

train_render:
	$(PYTHON) main.py --mode train --render --episodes_per_level $(episodes) --levels $(levels)

ai:
	$(PYTHON) main.py --mode ai --render

clean:
	rm -f q_table.pkl
	find . -type d -name "__pycache__" -exec rm -rf {} +
	@echo "Note: Run 'rm -rf venv' to remove virtual environment"
