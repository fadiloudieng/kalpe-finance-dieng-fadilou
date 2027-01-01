from datetime import datetime, timezone as dt_timezone

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone

from .models import Transaction
from .prevision import prevoir
from .tableau import alerte


class CloisonnementTests(TestCase):
    def setUp(self):
        self.awa = User.objects.create_user("awa")
        self.binta = User.objects.create_user("binta")
        self.transaction = Transaction.objects.create(
            utilisateur=self.binta, date_heure=timezone.now(), source="Wave",
            type_operation="paiement", libelle="Essai", montant_fcfa=1000,
            sens="debit", empreinte="abc",
        )

    def test_proprietaire_voit_sa_transaction(self):
        self.client.force_login(self.binta)
        self.assertEqual(self.client.get(f"/transactions/{self.transaction.pk}/").status_code, 200)

    def test_autre_utilisateur_recoit_404(self):
        self.client.force_login(self.awa)
        self.assertEqual(self.client.get(f"/transactions/{self.transaction.pk}/").status_code, 404)


class ImportTests(TestCase):
    ENTETE = "Transaction ID,Timestamp,Description,Amount,Currency\n"

    def envoyer(self, texte):
        fichier = SimpleUploadedFile("wave.csv", (self.ENTETE + texte).encode())
        return self.client.post("/importer/", {"releves": fichier})

    def test_reimport_sans_doublon_et_rejet_liste(self):
        self.client.force_login(User.objects.create_user("awa"))
        lignes = (
            "WV1,2026-03-01T10:00:00Z,Essai,-500,XOF\n"
            "WV2,date-fausse,Essai,-500,XOF\n"
        )
        self.envoyer(lignes)
        reponse = self.envoyer(lignes)
        self.assertEqual(Transaction.objects.count(), 1)
        self.assertContains(reponse, "Ligne 3")


class ClassementTests(TestCase):
    def test_import_donne_une_categorie(self):
        self.client.force_login(User.objects.create_user("awa"))
        texte = "Transaction ID,Timestamp,Description,Amount,Currency\nWV9,2026-03-01T10:00:00Z,loyer mars,-50000,XOF\n"
        self.client.post("/importer/", {"releves": SimpleUploadedFile("w.csv", texte.encode())})
        self.assertEqual(Transaction.objects.get().categorie, "LOGEM")
        self.assertContains(self.client.get("/transactions/"), "LOGEM")


class CorrectionTests(TestCase):
    def importer(self, utilisateur, numero, libelle):
        self.client.force_login(utilisateur)
        texte = f"Transaction ID,Timestamp,Description,Amount,Currency\n{numero},2026-03-01T10:00:00Z,{libelle},-500,XOF\n"
        self.client.post("/importer/", {"releves": SimpleUploadedFile("w.csv", texte.encode())})
        return Transaction.objects.get(utilisateur=utilisateur, libelle=libelle)

    def test_correction_apprise_pour_cet_utilisateur_seulement(self):
        awa = User.objects.create_user("awa")
        binta = User.objects.create_user("binta")
        t = self.importer(awa, "A1", "Achat Tangana Sy")
        self.client.post(f"/transactions/{t.pk}/corriger/", {"categorie": "HABILL"})
        self.assertEqual(self.importer(awa, "A2", "CB TANGANA SY").categorie, "HABILL")
        self.assertNotEqual(self.importer(binta, "B1", "CB TANGANA SY").categorie, "HABILL")


class PrevisionTests(TestCase):
    def test_mediane_des_douze_derniers_mois(self):
        self.assertEqual(prevoir([999999] + [100] * 11 + [5000]), 100)

    def test_budget_du_mois_suivant(self):
        awa = User.objects.create_user("awa")
        Transaction.objects.create(
            utilisateur=awa, date_heure=datetime(2026, 6, 5, tzinfo=dt_timezone.utc), source="Wave",
            type_operation="inconnu", libelle="loyer", montant_fcfa=50000, sens="debit",
            categorie="LOGEM", empreinte="x",
        )
        self.client.force_login(awa)
        reponse = self.client.get("/budget/")
        self.assertContains(reponse, "07/2026")
        self.assertEqual(reponse.context["total"], 50000)


class TableauTests(TestCase):
    def setUp(self):
        self.awa = User.objects.create_user("awa")
        for numero, (mois, montant) in enumerate([(5, 1000), (6, 9000)]):
            Transaction.objects.create(
                utilisateur=self.awa, date_heure=datetime(2026, mois, 5, tzinfo=dt_timezone.utc),
                source="Wave", type_operation="inconnu", libelle="loyer", montant_fcfa=montant,
                sens="debit", categorie="LOGEM", empreinte=str(numero),
            )
        self.client.force_login(self.awa)

    def test_alerte_quand_le_plafond_est_depasse(self):
        self.client.post("/tableau/", {"categorie": "LOGEM", "montant": "5000"})
        self.assertContains(self.client.get("/tableau/"), "Plafond dépassé")

    def test_filtre_de_periode(self):
        reponse = self.client.get("/tableau/?de=2026-05&a=2026-05")
        self.assertEqual(reponse.context["total"], 1000)

    def test_cloisonnement(self):
        self.client.force_login(User.objects.create_user("binta"))
        self.assertEqual(self.client.get("/tableau/").context["total"], 0)

    def test_bientot_atteint(self):
        self.assertEqual(alerte(800, 1000, 0), "Bientôt atteint")
