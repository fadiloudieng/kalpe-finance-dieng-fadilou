# Analyse d'erreurs du modèle de catégorisation

Validation sur des utilisateurs jamais vus (un pli GroupKFold) : 11 792 erreurs sur 137 343 transactions, soit 8,6 %.
Matrice de confusion : `matrice_confusion.png`. Les 20 erreurs sont tirées au hasard (graine 42), voir `erreurs.csv`.

| N° | Libellé | Vraie → prévue | Commentaire |
|---|---|---|---|
| 1 | Station Shop Baobab Ouakam | RESTO → TRANSP | La boutique d'une station vend à manger, mais « station » évoque le carburant |
| 2 | transfert à cheikh d. | TRANSP → FAMILLE | Un nom de personne ne dit pas le motif du transfert |
| 3 | Envoi 78*****60 | LOGEM → FAMILLE | Un numéro seul ne dit pas le motif |
| 4 | Paiement Marketplace Jaay | HABILL → LOISIR | Une place de marché vend de tout |
| 5 | Envoi 77*****93 | TRANSP → FAMILLE | Un numéro seul ne dit pas le motif |
| 6 | CB BOUCHERIE RUFISQUE 8 | RESTO → ALIM | Le libellé indique une boucherie, la réponse attendue est discutable |
| 7 | CB Chez Modou 3 | TRANSP → RESTO | « Chez » + prénom désigne plusieurs types de commerces |
| 8 | Chez Babacar 6 Pikine | TRANSP → ALIM | Même cause : enseigne sans activité visible |
| 9 | CB STATION SHOP BAOBAB | RESTO → TRANSP | Même cause que le n° 1 |
| 10 | Groupe Mendy | ALIM → LOISIR | Raison sociale sans indice |
| 11 | PAIEMENT ESPACE PIKINE 6 | RESTO → TRANSP | « Espace » ne dit rien de l'activité |
| 12 | Rokhaya Business 8 Ngor | LOISIR → RESTO | Raison sociale sans indice |
| 13 | POISSON ALIOUNE L. | EDUC → ALIM | Le mot « poisson » pousse vers l'alimentation, l'étiquette semble incohérente |
| 14 | Reçu de Khady G. | TELECOM → REVENU | C'est de l'argent reçu : l'étiquette TELECOM paraît erronée |
| 15 | Paiement Station Shop Baobab | RESTO → TRANSP | Même cause que le n° 1 |
| 16 | TAXI FAYE 5 MÉDINA | EDUC → TRANSP | Le libellé indique un taxi, la réponse attendue est discutable |
| 17 | Keur Omar 5 Keur-Massar | ALIM → RESTO | Enseigne qui peut vendre des courses ou des repas |
| 18 | LaboNgor 7 | LOISIR → ALIM | Mot collé (« LaboNgor ») que le modèle ne découpe pas, et étiquette surprenante |
| 19 | Paiement Ets Cissé 2 | ALIM → TRANSP | « Ets » + nom ne dit rien de l'activité |
| 20 | Marketplace Jaay Liberté | HABILL → LOISIR | Même cause que le n° 4 |

## Causes principales

- **Enseigne ambiguë ou sans indice** (1, 4, 7, 8, 9, 10, 11, 12, 15, 17, 19, 20) : 12 cas sur 20.
- **Transfert à une personne** (2, 3, 5) : le motif n'est pas écrit.
- **Libellé qui semble contredire l'étiquette** (6, 13, 14, 16, 18) : l'erreur n'est pas forcément celle du modèle.

## Pistes d'amélioration

- La correction apprise : l'utilisateur précise une fois la catégorie d'un commerce ou d'un proche.
- Des morceaux de mots (n-grammes de caractères) pour les mots collés et les fautes de frappe.
- Le montant et l'heure comme informations supplémentaires, à évaluer avant de les adopter.
