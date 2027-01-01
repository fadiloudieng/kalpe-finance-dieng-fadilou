# Kalpé Finance

Projet individuel de DIENG FADILOU: application web multi-utilisateurs qui importe des relevés simulés (Wave, Orange Money, banque), classe les dépenses, apprend des corrections et prévoit le budget du mois suivant.

## Installation et lancement
Il faut Python 3.12 ou plus et Docker Desktop (ouvert). Après le clone, dans le dossier du projet (un environnement virtuel est conseillé) :

```bash
cp .env.example .env
docker compose up -d --wait
pip install -r requirements.txt
python manage.py preparer_demo
python manage.py runserver
```

Ouvrir ensuite http://127.0.0.1:8000. Avec un PostgreSQL déjà installé, ne pas lancer Docker et mettre ses identifiants dans `.env`.

## Compte de démonstration
Utilisateur `demo`, mot de passe `Demo-Kalpe-2027` (compte local, données fictives).

## Données et modèle
Décompresser `kalpe_datasets.zip` dans `data/`, ce qui donne `data/kalpe_datasets/` (ignoré par Git). Sans modèle entraîné, l'application classe avec des règles de mots-clés. Pour entraîner le modèle et reproduire les résultats :

```bash
python scripts/nettoyer.py
python scripts/entrainer_modele.py
python scripts/rejouer_corrections.py
python scripts/prevoir_budget.py
```

## Tests
```bash
pytest
```

## Organisation
- `config/`, `comptes/`, `depenses/` : application Django
- `scripts/` : nettoyage, entraînement, prévision, rejeu
- `docs/` : audit, exploration, analyse des erreurs
- `predictions/` : les 3 fichiers notés

## Usage des outils d'IA
| Outil | Usage | Parties concernées |
|---|---|---|
| Claude (Anthropic) | Lecture du sujet, planning, premières pistes d'audit, rédaction des fichiers de départ | README.md, .gitignore, .env.example, scripts/audit.py, requirements.txt, scripts/nettoyer.py, docs/audit.md, scripts/explorer.py, docs/exploration.md, config/settings.py|
| Claude (Anthropic) | Code, tests et explications | comptes/, depenses/, config/urls.py, config/settings.py, depenses/regles.py, scripts/evaluer_regles.py, scripts/entrainer_modele.py, categories_test.csv, depenses/classer.py, depenses/models.py, scripts/analyser_erreurs.py, docs/analyse_erreurs.md, depenses/corrections.py, scripts/rejouer_corrections.py, scripts/analyser_erreurs.py, predictions/|
| Claude (Anthropic) | Code, tests et explications | Tableau de bord et alertes : depenses/tableau.py, depenses/views.py, depenses/templates/depenses/tableau.html |
| Claude (Anthropic) | Prévision, installation, tests et explications | depenses/prevision.py, scripts/prevoir_budget.py, depenses/test_formats.py, depenses/management/, docker-compose.yml, pytest.ini, requirements.txt, README.md |
