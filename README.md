# LearnToSlither

## Description

LearnToSlither est un projet d'implémentation du jeu Snake utilisant du
**Q-learning**.

L'agent apprend progressivement à : - éviter les murs et son propre
corps - maximiser sa survie - atteindre des pommes vertes (récompense) -
éviter les pommes rouges (malus)

------------------------------------------------------------------------

## Installation

``` bash
make install
```

------------------------------------------------------------------------

## Entraînement

``` bash
make train
```

Ou avec un nombre d'épisodes spécifique :

``` bash
python3 main.py --mode train --episodes 1000
```

------------------------------------------------------------------------

## Jouer

### Mode terminal

``` bash
make play
```

### Mode graphique (recommandé)

``` bash
make gui
```

------------------------------------------------------------------------

## Mode manuel

### Terminal

``` bash
make manual
```

### Graphique

``` bash
make manual-gui
```

------------------------------------------------------------------------

## Évaluation

``` bash
make eval
```

------------------------------------------------------------------------

## Comparaison des modèles

``` bash
make compare
```

------------------------------------------------------------------------

## Modèles sauvegardés

Après entraînement :

-   `q_model_1.json`
-   `q_model_10.json`
-   `q_model_100.json`
-   `q_model_1000.json`
-   `q_model_best_reward.json`
-   `q_model_best_length.json`
-   `q_model.json`

------------------------------------------------------------------------

## Commandes utiles

``` bash
make help
make lint
make clean
make fclean
make re
```

------------------------------------------------------------------------

## Contrôles (GUI)

-   Flèches / WASD : déplacer le serpent
-   SPACE : pause
-   T : step mode
-   N : avancer d'un pas
-   -   / - : vitesse
-   R : reset
-   ESC : quitter

------------------------------------------------------------------------

