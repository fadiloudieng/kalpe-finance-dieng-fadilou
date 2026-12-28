from django.contrib.auth.models import User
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
