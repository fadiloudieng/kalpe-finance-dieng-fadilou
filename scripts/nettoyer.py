import pandas as pd

df = pd.read_csv("data/kalpe_datasets/transactions_train.csv")

# 1. Retirer les lignes répétées à l'identique
df = df.drop_duplicates()
# Retirer les espaces invisibles avant et après
df["source"] = df["source"].str.strip()
# 2. Une seule écriture par source
df["source"] = df["source"].replace({
    "WAVE": "Wave",
    "OM": "Orange Money",
    "banque": "Banque",
    "especes": "Espèces",
})

# 3. Libellé vide : texte vide, la ligne est gardée
df["libelle"] = df["libelle"].fillna("")
# 4. Deux formats de date : on les lit séparément
iso = pd.to_datetime(df["date_heure"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
fr = pd.to_datetime(df["date_heure"], format="%d/%m/%Y %H:%M", errors="coerce")
df["date_heure"] = iso.fillna(fr)
print("Dates illisibles :", df["date_heure"].isna().sum())
print("Période :", df["date_heure"].min(), "->", df["date_heure"].max())
# 5. Montants négatifs : erreur de signe, "sens" donne la direction
df["montant_fcfa"] = df["montant_fcfa"].abs()

# 6. Montants extrêmes : signalés, pas supprimés
mediane = df.groupby(["user_id", "type_operation"])["montant_fcfa"].transform("median")
df["montant_suspect"] = df["montant_fcfa"] > 30 * mediane
print("Montants suspects :", df["montant_suspect"].sum())
df.to_csv("data/transactions_propres.csv", index=False)

print("Lignes :", len(df))
print(df["source"].value_counts())