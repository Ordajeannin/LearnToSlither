PYTHON      = python3
MAIN        = main.py
MODEL       = models/q_model_1000.json
FINAL_MODEL = models/q_model.json

.PHONY: help install train train100 train1000 play play-final gui manual manual-gui random eval compare lint clean fclean re

help:
	@echo "Targets disponibles :"
	@echo "  make install       -> installe pygame et flake8"
	@echo "  make train         -> train 1000 épisodes"
	@echo "  make train100      -> train 100 épisodes"
	@echo "  make train1000     -> train 1000 épisodes"
	@echo "  make play          -> play terminal avec q_model_1000"
	@echo "  make play-final    -> play terminal avec q_model"
	@echo "  make play-gui      -> play GUI avec q_model_1000"
	@echo "  make manual        -> mode manuel terminal"
	@echo "  make manual-gui    -> mode manuel GUI"
	@echo "  make random        -> mode aléatoire terminal"
	@echo "  make eval          -> évalue q_model_1000"
	@echo "  make compare       -> compare tous les checkpoints"
	@echo "  make norm          -> lance flake8"
	@echo "  make clean         -> supprime __pycache__"
	@echo "  make fclean        -> clean + supprime les modèles"
	@echo "  make re            -> fclean puis train"

install:
	$(PYTHON) -m pip install pygame flake8

train:
	$(PYTHON) $(MAIN) --mode train --episodes 1000

train100:
	$(PYTHON) $(MAIN) --mode train --episodes 100

train1000:
	$(PYTHON) $(MAIN) --mode train --episodes 1000

play:
	$(PYTHON) $(MAIN) --mode play --model $(MODEL)

play-final:
	$(PYTHON) $(MAIN) --mode play --model $(FINAL_MODEL)

play-gui:
	$(PYTHON) $(MAIN) --mode play-gui --model $(MODEL)

manual:
	$(PYTHON) $(MAIN) --mode manual

manual-gui:
	$(PYTHON) $(MAIN) --mode manual-gui

random:
	$(PYTHON) $(MAIN) --mode random

eval:
	$(PYTHON) $(MAIN) --mode evaluate --model $(MODEL) --episodes 100

compare:
	$(PYTHON) $(MAIN) --mode compare --episodes 100

norm:
	$(PYTHON) -m flake8 .

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

fclean: clean
	rm -rf models

re: fclean train