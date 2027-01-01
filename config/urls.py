from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from comptes import views
from depenses import views as depenses_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("transactions/<int:pk>/", depenses_views.detail, name="transaction"),
    path("transactions/", depenses_views.liste, name="liste"),
    path("transactions/<int:pk>/corriger/", depenses_views.corriger, name="corriger"),
    path("budget/", depenses_views.budget, name="budget"),
    path("tableau/", depenses_views.tableau, name="tableau"),
    path("importer/", depenses_views.importer, name="importer"),
    path("", views.accueil, name="accueil"),
    path("inscription/", views.inscription, name="inscription"),
    path("connexion/", LoginView.as_view(), name="login"),
    path("deconnexion/", LogoutView.as_view(), name="logout"),
]
