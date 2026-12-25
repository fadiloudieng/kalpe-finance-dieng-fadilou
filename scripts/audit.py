import pandas as pd

df = pd.read_csv("data/kalpe_datasets/transactions_train.csv")

print("Taille (lignes, colonnes) :", df.shape)
print("\nValeurs manquantes :")
print(df.isna().sum())
print("\nDoublons exacts :", df.duplicated().sum())
print("\nSources :")
print(df["source"].value_counts())
print("\nMontants :")
print(df["montant_fcfa"].describe())