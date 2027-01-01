from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Crée les tables et le compte de démonstration (données fictives)"

    def handle(self, *args, **options):
        call_command("migrate")
        utilisateur, _ = User.objects.get_or_create(username="demo")
        utilisateur.set_password("Demo-Kalpe-2027")
        utilisateur.save()
        self.stdout.write("Compte prêt : demo / Demo-Kalpe-2027")
