# Audit de transactions_train.csv (423 495 lignes)

| Anomalie | Lignes | Traitement | Justification |
|---|---|---|---|
| Doublons exacts | 4 193 | Supprimés | Évite de compter deux fois une opération |
| Sources mal écrites (dont "WAVE " avec espace) | 16 772 | Unifiées en 4 sources | Totaux par source corrects |
| Libellés vides | 2 096 | Gardés, texte vide | Le montant reste réel |
| Catégories vides | 8 386 | À exclure de l'entraînement | Pas de bonne réponse à apprendre |
| Dates au format JJ/MM/AAAA | 12 579 | Converties | Évite d'inverser jour et mois |
| Montants négatifs | 1 677 | Valeur absolue | "sens" donne déjà la direction |
| Montants extrêmes | 420 | Signalés | Seuil : 30 fois la médiane par utilisateur et type |

Limite : le seuil de 30 peut signaler un gros achat réel.
Les nombres après la première ligne du tableau sont comptés sans les doublons.