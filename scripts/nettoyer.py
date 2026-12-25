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

df.to_csv("data/transactions_propres.csv", index=False)

print("Lignes :", len(df))
print(df["source"].value_counts())