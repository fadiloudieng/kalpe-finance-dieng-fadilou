from django.contrib.auth.models import User
from django.test import TestCase


class ComptesTests(TestCase):
    def test_page_privee_redirige_un_visiteur(self):
        reponse = self.client.get("/")
        self.assertRedirects(reponse, "/connexion/?next=/")

    def test_inscription_hache_le_mot_de_passe(self):
        mot = "Essai-Kalpe-2026"
        self.client.post("/inscription/", {"username": "awa", "password1": mot, "password2": mot})
        self.assertNotEqual(User.objects.get(username="awa").password, mot)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_deconnexion(self):
        self.client.force_login(User.objects.create_user("awa"))
        self.client.post("/deconnexion/")
        self.assertEqual(self.client.get("/").status_code, 302)
