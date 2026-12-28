from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from .models import Transaction


@login_required
def detail(request, pk):
    # On cherche seulement parmi les transactions de l'utilisateur : sinon 404
    t = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    return JsonResponse({"libelle": t.libelle, "montant_fcfa": t.montant_fcfa})
