from django.conf import settings
from django.db import models


class Transaction(models.Model):
    # Chaque transaction appartient à un seul compte (EF2)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_heure = models.DateTimeField()
    source = models.CharField(max_length=20)
    type_operation = models.CharField(max_length=30)
    libelle = models.CharField(max_length=255, blank=True)
    montant_fcfa = models.PositiveBigIntegerField()
    sens = models.CharField(max_length=6)
    categorie = models.CharField(max_length=10, blank=True)
    confiance = models.FloatField(null=True, blank=True)
    # Signature de l'opération, pour ne pas l'importer deux fois (EF4)
    empreinte = models.CharField(max_length=64)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["utilisateur", "empreinte"], name="transaction_unique"),
        ]
        indexes = [models.Index(fields=["utilisateur", "date_heure"])]


class Correction(models.Model):
    # Une correction ne vaut que pour l'utilisateur qui l'a faite (EF6)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    commerce = models.CharField(max_length=255)
    categorie = models.CharField(max_length=10)
    date = models.DateTimeField(auto_now_add=True)


class Plafond(models.Model):
    # Montant mensuel à ne pas dépasser, par utilisateur et par catégorie (EF8)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    categorie = models.CharField(max_length=10)
    montant_fcfa = models.PositiveBigIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["utilisateur", "categorie"], name="plafond_unique"),
        ]
