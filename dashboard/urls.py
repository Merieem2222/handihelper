# dashboard/urls.py - REMPLACEZ par :

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Pages publiques
path('', views.landing, name='landing'),  # Page d'accueil publique
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Pages protégées (nécessitent d'être connecté)
    path('dashboard/', views.dashboard, name='dashboard'),
    path('chat/', views.chat, name='chat'),
    path('donateurs/', views.donateurs, name='donateurs'),
    path('api/chat/', views.chat_api, name='chat_api'),

    # URLs de réinitialisation de mot de passe (Django les gère automatiquement)
    path('password_reset/',
         auth_views.PasswordResetView.as_view(
             template_name='dashboard/password_reset.html',
             email_template_name='dashboard/password_reset_email.html',  # <-- IMPORTANT
             subject_template_name='dashboard/password_reset_subject.txt',  # <-- IMPORTANT
             html_email_template_name='dashboard/password_reset_email.html'
         ),
         name='password_reset'),

    path('password_reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='dashboard/password_reset_done.html'
         ),
         name='password_reset_done'),

    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='dashboard/password_reset_confirm.html'
         ),
         name='password_reset_confirm'),

    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='dashboard/password_reset_complete.html'
         ),
         name='password_reset_complete'),
    # Articles
    path('articles/', views.articles_view, name='articles'),
    path('article/<slug:slug>/', views.article_detail, name='article_detail'),

    # Recettes
    path('recettes/', views.recettes_view, name='recettes'),
    path('recette/<slug:slug>/', views.recette_detail, name='recette_detail'),

    # Favoris
    path('favori/<str:type_obj>/<int:id_obj>/', views.ajouter_favori, name='ajouter_favori'),
    path('proposer-recette/', views.proposer_recette, name='proposer_recette'),
    path('article/<slug:slug>/modifier/', views.modifier_article, name='modifier_article'),
    path('article/<slug:slug>/commenter/', views.ajouter_commentaire, name='ajouter_commentaire'),
    path('mes-propositions/', views.mes_propositions, name='mes_propositions'),
]