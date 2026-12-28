from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone

from .models import Transaction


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
