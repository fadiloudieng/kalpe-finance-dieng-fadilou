import sys

import pandas as pd
from sklearn.metrics import classification_report, f1_score

sys.path.append(".")  # pour trouver le dossier depenses
from depenses.regles import categoriser

df = pd.read_csv("data/transactions_propres.csv")
df = df.dropna(subset=["categorie"])  # on ne note que les lignes étiquetées
prevu = [categoriser(l, t) for l, t in zip(df["libelle"].fillna(""), df["type_operation"])]

print(classification_report(df["categorie"], prevu, digits=3))
print("F1 macro des règles :", round(f1_score(df["categorie"], prevu, average="macro"), 3))
