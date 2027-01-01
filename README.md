# Kalpé Finance

Projet individuel de DIENG FADILOU: application web multi-utilisateurs qui importe des relevés simulés (Wave, Orange Money, banque), classe les dépenses, apprend des corrections et prévoit le budget du mois suivant.

**État :** projet démarré le 24 décembre 2026, application pas encore développée.

## Données
Décompresser l'archive fournie `kalpe_datasets.zip` dans `data/`, ce qui donne `data/kalpe_datasets/`. Ce dossier est ignoré par Git. Toutes les données sont synthétiques.

## Installation et lancement
À compléter (5 commandes au plus).

## Compte de démonstration
À compléter.

## Usage des outils d'IA
| Outil | Usage | Parties concernées |
|---|---|---|
| Claude (Anthropic) | Lecture du sujet, planning, premières pistes d'audit, rédaction des fichiers de départ | README.md, .gitignore, .env.example, scripts/audit.py, requirements.txt, scripts/nettoyer.py, docs/audit.md, scripts/explorer.py, docs/exploration.md, config/settings.py|
| Claude (Anthropic) | Code, tests et explications | comptes/, depenses/, config/urls.py, config/settings.py, depenses/regles.py, scripts/evaluer_regles.py, scripts/entrainer_modele.py, categories_test.csv, depenses/classer.py, depenses/models.py, scripts/analyser_erreurs.py, docs/analyse_erreurs.mddepenses/corrections.py, scripts/rejouer_corrections.py, scripts/analyser_erreurs.py, corrections_rejeu.csv, predictions/budget_juillet_2026.csv|
| Claude (Anthropic) | Code, tests et explications | Tableau de bord et alertes : depenses/tableau.py, depenses/views.py, depenses/templates/depenses/tableau.html |