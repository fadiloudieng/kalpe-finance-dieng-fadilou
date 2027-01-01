from django.test import SimpleTestCase

from .importer import lire_releve


class FormatsTests(SimpleTestCase):
    def test_orange_money_en_cp1252(self):
        texte = (
            "Référence;Date;Opération;Libellé;Montant;Sens\n"
            "OM1;05/03/2026 10:00;paiement_marchand;Épicerie;8 600 FCFA;Débit\n"
        )
        lignes, rejets = lire_releve(texte.encode("cp1252"))
        self.assertEqual((lignes[0]["montant_fcfa"], lignes[0]["sens"], rejets), (8600, "debit", []))

    def test_banque_avec_preambule(self):
        texte = (
            "Relevé fictif\n\n"
            "Date opération;Libellé;Débit;Crédit\n"
            "05/03/2026;CB Marché;22 500,00;\n"
        )
        lignes, rejets = lire_releve(texte.encode("utf-8-sig"))
        self.assertEqual((lignes[0]["montant_fcfa"], lignes[0]["source"], rejets), (22500, "Banque", []))
