import pandas as pd

df = pd.read_csv("data/transactions_propres.csv", parse_dates=["date_heure"])
# Dépenses : sorties d'argent, sans les montants suspects
dep = df[(df["sens"] == "debit") & (~df["montant_suspect"])]

print("1. Part des jours 1 à 10 (%)")
debut = dep["date_heure"].dt.day <= 10
print(round(dep.loc[debut, "montant_fcfa"].sum() / dep["montant_fcfa"].sum() * 100, 1))

print("\n2. Parts par catégorie (%) : opérations et montants")
cat = dep.groupby("categorie")["montant_fcfa"].agg(["count", "sum"])
print((cat / cat.sum() * 100).round(1))

print("\n3. Dépense moyenne par utilisateur actif et par mois")
mois = dep.groupby(dep["date_heure"].dt.to_period("M"))
print((mois["montant_fcfa"].sum() / mois["user_id"].nunique()).round().tail(8))