"""Modèle appris : TF-IDF sur le libellé + régression logistique."""
import sys

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

sys.path.append(".")
from depenses.regles import normaliser


def texte(df):
    # Le type d'opération devient un "mot" ajouté au libellé
    libelles = df["libelle"].fillna("").map(normaliser)
    return "type_" + df["type_operation"] + " " + libelles


def nouveau_modele():
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=3),  # mots et paires de mots
        LogisticRegression(C=5, max_iter=200),
    )


train = pd.read_csv("data/transactions_propres.csv").dropna(subset=["categorie"])
X, y = texte(train), train["categorie"]

# Validation par utilisateur : on note sur des personnes jamais vues
prevu = y.copy()
for i, (app, val) in enumerate(GroupKFold(n_splits=3).split(X, y, train["user_id"]), 1):
    print("Pli", i, "sur 3...")
    modele = nouveau_modele().fit(X.iloc[app], y.iloc[app])
    prevu.iloc[val] = modele.predict(X.iloc[val])

print(classification_report(y, prevu, digits=3))
print("F1 macro du modèle :", round(f1_score(y, prevu, average="macro"), 3))

# Modèle final sur toutes les données, puis prédiction du test
modele = nouveau_modele().fit(X, y)
joblib.dump(modele, "data/modele.joblib", compress=3)

test = pd.read_csv("data/kalpe_datasets/transactions_test.csv")
pd.DataFrame(
    {"transaction_id": test["transaction_id"], "categorie_predite": modele.predict(texte(test))}
).to_csv("predictions/categories_test.csv", index=False)
print("categories_test.csv :", len(test), "lignes")
