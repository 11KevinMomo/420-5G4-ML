# Atelier ML

## Première partie

Dans le répertoire `apprentissage/`

## Deuxième Partie

Dans le répertoire `analyse_image/`

## Troisième partie

Dans le répertoire `agent/` : interface graphique Python (`customTkinter`) en noir et blanc remplaçant la CLI du TP C++ de gestion de bibliothèque, connectée à la logique C++ via `pybind11`.

### Structure de `agent/`

* `cpp/` : code source C++ original (`Book`, `User`, `Library`, `FileManager`), `bindings.cpp` (`pybind11`) et `CMakeLists.txt`
* `data/` : fichiers de données (`books.txt`, `users.txt`)
* `gui.py` : interface graphique `customTkinter` (recherche, filtres, ajout/suppression de livres, gestion des utilisateurs, emprunts/retours, statistiques, sauvegarde et backup)
* `test_bindings.py` : script de validation du module natif `bibliotheque_native`
* `agents.md` : suivi de l'état du projet et du plan pour `opencode`
* `chatsLogs/` : historique des échanges exportés au format Markdown

### Compilation et lancement (Windows / PowerShell)

1. Installer les dépendances Python :
   py -m pip install cmake pybind11 customtkinter

2. Voir l'interface :
    py gui.py