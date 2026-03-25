# ♿ HandiHelper — Plateforme Web IA d'Aide aux Familles d'Enfants Handicapés

> Application web complète combinant chatbot IA, analyse de données associatives, dashboard gamifié, système de recettes adaptées et plateforme de don de matériel — le tout pensé pour accompagner les mamans d'enfants en situation de handicap au quotidien.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?style=flat-square&logo=django&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=flat-square&logo=bootstrap&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Folium](https://img.shields.io/badge/Folium-Cartes-77B829?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)

---

## 🎯 Le problème

En France, **168 000+ associations** sont enregistrées rien qu'à Paris. Pour une famille confrontée au handicap d'un enfant, trouver les bonnes ressources — associations, recettes adaptées, matériel spécialisé — est un vrai parcours du combattant. HandiHelper centralise tout en une seule plateforme accessible et bienveillante.

---

## 🚀 Fonctionnalités

### 🤖 HandiBot — Chatbot IA intelligent
- Moteur de recherche sémantique dans une base de FAQ spécialisée handicap
- Extraction automatique des mots-clés importants (filtrage des stop words)
- Système de score de confiance (haute / moyenne / connexe)
- Réponses d'urgence contextuelles (fièvre, paralysie, situations critiques)
- Historique des conversations par session
- Interface de chat en temps réel via AJAX

### 📊 Dashboard gamifié
- Tableau de bord personnalisé avec message d'accueil
- Système de points, badges et niveaux de progression
- Mini-jeux éducatifs quotidiens
- Suivi de la progression hebdomadaire
- Chat express avec questions fréquentes pré-remplies

### 📝 Articles & Blog
- Articles éducatifs catégorisés (avec filtrage par catégorie)
- Système de likes, vues et temps de lecture
- Commentaires avec notation (1-5 étoiles)
- Modification avec historique des versions
- Niveaux de difficulté (débutant / intermédiaire / avancé)

### 🍽️ Recettes adaptées
- Recettes spécifiquement conçues pour les besoins nutritionnels des enfants handicapés
- Filtrage par type de repas et difficulté
- Système de favoris et compteur de tentatives
- Propositions de recettes par la communauté (avec modération)
- Champ "Adapté pour" (dysphagie, allergie gluten, etc.)

### 🎁 Plateforme de don de matériel
- Catalogue de matériel adapté gratuit (fauteuils, jeux sensoriels, tablettes CAA…)
- Filtrage par catégorie (mobilité, confort, activités)
- Système de réservation via WhatsApp
- Possibilité de proposer un don

### 🔐 Authentification complète
- Inscription / Connexion / Déconnexion
- Réinitialisation de mot de passe par email
- Pages protégées par `@login_required`
- Profil utilisateur

### 📈 Analyse de données RNA (module Streamlit)
- Analyse de **168 025 associations** parisiennes (données RNA — Ministère de l'Intérieur)
- Dashboard global : statuts, arrondissements, décennies, thématiques
- Dashboard handicap : filtrage par type (autisme, surdité, cécité, moteur, mental)
- Carte interactive Folium des associations par arrondissement
- Word Cloud des thématiques
- Export CSV et rapport automatique

---

## 🏗️ Architecture du projet

```
handihelper/
├── manage.py                          # Point d'entrée Django
├── handihelper/                        # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── dashboard/                         # Application principale
│   ├── models.py                      # 12 modèles (FAQ, Articles, Recettes, Favoris...)
│   ├── views.py                       # Chatbot IA + toutes les vues
│   ├── forms.py                       # Formulaires personnalisés
│   ├── urls.py                        # Routes
│   └── templates/dashboard/
│       ├── base.html                  # Template de base (navbar, footer, animations)
│       ├── landing.html               # Page d'accueil publique
│       ├── login.html                 # Connexion
│       ├── dashboard.html             # Tableau de bord gamifié
│       ├── chat.html                  # Interface chatbot IA
│       ├── articles.html              # Liste des articles
│       ├── recettes.html              # Recettes adaptées
│       ├── donateurs.html             # Plateforme de don
│       ├── proposer_recette.html      # Formulaire proposition
│       ├── modifier_article.html      # Édition d'article
│       └── password_reset*.html       # Flux de récupération mot de passe
├── RNA.py                             # Script d'analyse exploratoire (EDA)
├── appr.py                            # Dashboard Streamlit — vue globale RNA
├── Rnaapp.py                          # Dashboard Streamlit — focus handicap
├── check_json.py                      # Utilitaire de validation JSON
├── Handb.json                         # Base de connaissances FAQ handicap
├── db.sqlite3                         # Base de données SQLite
└── requirements.txt                   # Dépendances Python
```

---

## 📸 Aperçus

### Analyse globale des associations RNA
![Analyse RNA](analyse_associations_paris.png)

### Répartition historique
![Périodes historiques](periode_historique_associations.png)

---

## 🗃️ Modèles de données (12 modèles)

| Modèle | Description |
|--------|-------------|
| `FAQJson` | Base de connaissances du chatbot (question, réponse, tags, urgence) |
| `Conversation` / `Message` | Historique des sessions de chat |
| `ChatLog` | Logs détaillés (score confiance, source réponse, temps de réponse) |
| `Article` | Articles éducatifs avec slug, catégorie, vues, likes |
| `CategorieArticle` | Catégories d'articles |
| `Recette` | Recettes adaptées avec ingrédients, étapes, difficulté |
| `PropositionRecette` | Propositions communautaires (avec modération) |
| `MaterielDon` | Catalogue de matériel à donner |
| `Favori` | Favoris utilisateur (articles + recettes) |
| `Commentaire` / `CommentaireArticle` | Commentaires avec notation |
| `ProgressionUtilisateur` | Gamification (points, niveau, badges) |
| `HistoriqueModification` | Versioning des articles |

---

## ⚙️ Installation

```bash
# Cloner le repo
git clone https://github.com/Merieem2222/handihelper.git
cd handihelper

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Appliquer les migrations
python manage.py migrate

# Charger les données FAQ
python manage.py loaddata Handb.json

# Créer un superutilisateur
python manage.py createsuperuser

# Lancer le serveur Django
python manage.py runserver
```

### Lancer les dashboards Streamlit
```bash
# Dashboard global RNA
streamlit run appr.py

# Dashboard focus handicap
streamlit run Rnaapp.py
```

---

## 🛠️ Stack technique

| Composant | Technologies |
|-----------|-------------|
| **Backend** | Django 4.2, Python 3.9+ |
| **Frontend** | Bootstrap 5.3, HTML5, CSS3, JavaScript, jQuery |
| **Chatbot IA** | SmartChatbot (recherche sémantique, extraction mots-clés, score de confiance) |
| **Dashboards data** | Streamlit, Plotly, Matplotlib, Seaborn |
| **Cartographie** | Folium, Streamlit-Folium |
| **NLP** | Sentence-Transformers, PyTorch |
| **Base de données** | SQLite3 |
| **UI/UX** | Glassmorphism, animations CSS, gamification |
| **Données** | RNA — Ministère de l'Intérieur (168 025 associations) |

---

## 🧠 Ce que j'ai appris

- Concevoir une **application web full-stack** de A à Z (Django + frontend moderne)
- Implémenter un **chatbot IA** avec recherche par mots-clés et scoring de confiance
- Travailler avec un **dataset gouvernemental réel** de 168 000+ entrées
- Créer un système de **gamification** (points, badges, progression)
- Développer une architecture **multi-interface** (Django + Streamlit)
- Intégrer des **cartes interactives** Folium dans un dashboard
- Concevoir un projet à **fort impact social** pour une cause qui compte

---

## 👩‍💻 Auteure

**Meriem DABDOUBI** — Étudiante B3 Data & IA @ ECE Paris  
[GitHub](https://github.com/Merieem2222)

---

*Projet réalisé dans le cadre de ma formation en Data & Intelligence Artificielle à l'ECE Paris — 2025*
