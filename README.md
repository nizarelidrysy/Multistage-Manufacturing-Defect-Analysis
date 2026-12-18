# Multistage Manufacturing : Cleaning & Descriptive Analysis

Analyse de la qualité des données d'une chaîne de production à deux étapes.

## Données
- 14 088 lignes et 116 colonnes, une mesure par seconde, le 6 mars 2019.
- 15 points de mesure après Stage 1 et 15 points après Stage 2.

## Installation
```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
Placer `Multistage-Manufacturing-Facility.csv` dans `data/raw`.

## Utilisation
```
python main.py
```

## Structure
| Fichier | Rôle |
|---|---|
| `src/config.py` | Chemins des fichiers |
| `src/load_data.py` | Chargement des données |
| `src/audit.py` | Types et rôles des colonnes |
| `src/quality.py` | Zéros, doublons et temps |
| `src/outliers.py` | Valeurs aberrantes et pics |
| `src/cleaning.py` | Nettoyage et export |
| `src/errors.py` | Erreurs signées et absolues |
| `src/tolerance.py` | Taux hors tolérance |
| `src/descriptive.py` | Statistiques et comparaison |
| `src/plots.py` | Graphiques |

## Résultats principaux
- 79 593 cellules invalides marquées comme manquantes, sans supprimer de ligne.
- M1 est le point le plus éloigné de sa cible dans les deux stages.
- Stage 2 n'est pas globalement meilleur que Stage 1 : cela dépend du point et de l'unité.
- Certaines variations des machines suivent les changements de matière première.

## Limites
- La tolérance de 5 % est une hypothèse, pas une norme officielle.
- La signification des zéros doit être confirmée par l'usine.
- Les données couvrent une seule journée, environ 3 h 55.