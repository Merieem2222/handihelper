from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Q
import json
import re
from datetime import datetime
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import (
    Article,
    CategorieArticle,
    Recette,
    Favori,
    FAQJson,
    MaterielDon,
    Conversation,
    Message,
    ChatLog
)


try:
    from dashboard.models import FAQJson

    MODELS_EXIST = True
except ImportError:
    MODELS_EXIST = False


class SmartChatbot:


    def find_answer(self, user_question):

        question_lower = user_question.lower()

        # 1. Si pas de base de données
        if not MODELS_EXIST:
            return self._emergency_response(question_lower)

        try:
            # 2. Extraire les mots IMPORTANTS
            important_words = self._extract_important_words(question_lower)
            print(f" Recherche pour: {user_question}")
            print(f" Mots importants: {important_words}")

            if not important_words:
                return self._emergency_response(question_lower)

            # 3. Recherche PAR ORDRE DE PRIORITÉ

            # A. Chercher chaque mot dans les QUESTIONS
            for word in important_words:
                results = FAQJson.objects.filter(question__icontains=word)
                if results.exists():
                    faq = results.first()
                    print(f" Trouvé dans question: '{word}' -> {faq.id_original}")
                    return self._format_faq(faq, 0.9)

            # B. Chercher dans les RÉPONSES
            for word in important_words:
                results = FAQJson.objects.filter(reponse__icontains=word)
                if results.exists():
                    faq = results.first()
                    print(f" Trouvé dans réponse: '{word}' -> {faq.id_original}")
                    return self._format_faq(faq, 0.7)

            # C. Si RIEN trouvé, prendre une FAQ au HASARD
            # Mais d'abord, réponse intelligente selon les mots-clés
            emergency_resp = self._smart_emergency_response(important_words, user_question)
            if emergency_resp:
                return emergency_resp

            # D. Dernier recours: première FAQ
            first_faq = FAQJson.objects.first()
            if first_faq:
                print(f"Aucune correspondance -> première FAQ: {first_faq.id_original}")
                return self._format_faq(first_faq, 0.3)

        except Exception as e:
            print(f"Erreur: {e}")

        # Fallback ultime
        return self._emergency_response(question_lower)

    def _extract_important_words(self, text):
        """Extrait les mots importants (pas les mots vides)"""
        # Mots à ignorer (trop communs)
        stop_words = {
            'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses',
            'notre', 'nos', 'votre', 'vos', 'leur', 'leurs',
            'enfant', 'enfants', 'handicapé', 'handicapée', 'handicap',
            'avoir', 'être', 'faire', 'dire', 'pouvoir', 'vouloir',
            'comment', 'quel', 'quelle', 'quels', 'quelles',
            'pourquoi', 'quand', 'où', 'qui', 'que', 'est-ce'
        }

        # Nettoyer
        text = re.sub(r'[^\w\s]', ' ', text)
        words = text.split()

        # Garder les mots longs et significatifs
        important = []
        for word in words:
            word_lower = word.lower()
            if (len(word_lower) > 3 and
                    word_lower not in stop_words and
                    not word_lower.isdigit()):
                important.append(word_lower)

        return list(set(important))

    def _smart_emergency_response(self, keywords, original_question):
        """Réponse intelligente selon les mots-clés"""

        # Mapping mot-clé → réponse
        keyword_responses = {
            'vaccinal': {
                'id': 'VACC001',
                'question': 'Calendrier vaccinal adapté',
                'reponse': 'Consultez votre pédiatre pour un calendrier personnalisé selon le handicap.',
                'tags': ['vaccin', 'santé'],
                'score': 0.8
            },
            'fièvre': {
                'id': 'URG001',
                'question': 'Fièvre élevée - URGENCE',
                'reponse': 'Fièvre à 39°C : Contactez le 15 ou votre médecin. Surveillez la respiration.',
                'tags': ['urgence', 'fièvre'],
                'score': 0.9
            },
            'paralysé': {
                'id': 'PAR001',
                'question': 'Enfant paralysé - Prise en charge',
                'reponse': 'Pour enfant paralysé : Vérifiez position, surveillez respiration, contactez médecin.',
                'tags': ['paralysie', 'urgence'],
                'score': 0.85
            },
            'urgence': {
                'id': 'URG002',
                'question': 'Situation urgente',
                'reponse': 'En urgence : Composez le 15, précisez le handicap, préparez le dossier médical.',
                'tags': ['urgence'],
                'score': 0.8
            }
        }

        # Chercher un mot-clé correspondant
        for keyword in keywords:
            for key, response in keyword_responses.items():
                if key in keyword or keyword in key:
                    print(f"🎯 Réponse d'urgence pour: '{keyword}'")
                    return response

        return None

    def _format_faq(self, faq, score):
        """Formate une FAQ"""
        return {
            'id': getattr(faq, 'id_original', 'UNKNOWN'),
            'question': getattr(faq, 'question', ''),
            'reponse': getattr(faq, 'reponse', ''),
            'tags': getattr(faq, 'tags', []),
            'score': score,
            'urgence': getattr(faq, 'urgence', 'normale')
        }

    def _emergency_response(self, question):
        """Réponse d'urgence quand rien ne fonctionne"""
        return {
            'id': 'EMERGENCY',
            'question': 'Besoin d\'assistance',
            'reponse': f'Pour votre question: "{question[:50]}..." - Contactez-nous via WhatsApp.',
            'tags': ['urgence', 'assistance'],
            'score': 0.2
        }

    def format_html(self, result):
        """Formate en HTML"""
        score_percent = int(result['score'] * 100)

        if score_percent > 70:
            alert_class = 'success'
            score_text = 'Haute confiance'
        elif score_percent > 40:
            alert_class = 'warning'
            score_text = 'Confiance moyenne'
        else:
            alert_class = 'info'
            score_text = 'Information connexe'

        return f"""
<div class="alert alert-{alert_class}">
    <h5><i class="fas fa-robot"></i> HandiBot</h5>
    <p><strong>{result['question']}</strong></p>
    <p>{result['reponse'].replace(chr(10), '<br>')}</p>
    <hr>
    <div class="d-flex justify-content-between">
        <span class="badge bg-secondary">{score_text}: {score_percent}%</span>
        <small class="text-muted">ID: {result['id']}</small>
    </div>
</div>
"""


# Instance globale
chatbot = SmartChatbot()


def chat_api(request):
    """API du chatbot"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            question = data.get('message', '').strip()

            if not question:
                return JsonResponse({
                    'success': True,
                    'response': '<div class="alert alert-info">🤖 Posez votre question</div>',
                    'timestamp': datetime.now().strftime('%H:%M')
                })

            # Rechercher
            result = chatbot.find_answer(question)

            # Formater
            response_html = chatbot.format_html(result)

            return JsonResponse({
                'success': True,
                'response': response_html,
                'timestamp': datetime.now().strftime('%H:%M')
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'response': f'<div class="alert alert-danger">Erreur: {str(e)}</div>',
                'timestamp': datetime.now().strftime('%H:%M')
            })

    return JsonResponse({'error': 'POST required'}, status=400)


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def login_view(request):
    """Page de connexion"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Bienvenue {username} !")
                return redirect('dashboard')
    else:
        form = AuthenticationForm()

    return render(request, 'dashboard/login.html', {'form': form})


def register_view(request):
    """Page d'inscription - version MANUELLE"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        # Récupère les données MANUELLEMENT
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        # Validation simple
        errors = []
        if not username:
            errors.append("Le nom d'utilisateur est requis")
        if not email or '@' not in email:
            errors.append("Email invalide")
        if not password1 or len(password1) < 8:
            errors.append("Mot de passe trop court (min 8 caractères)")
        if password1 != password2:
            errors.append("Les mots de passe ne correspondent pas")

        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            try:
                from django.contrib.auth.models import User

                # Vérifie si email existe déjà
                if User.objects.filter(email=email).exists():
                    messages.error(request, "Cet email est déjà utilisé")
                elif User.objects.filter(username=username).exists():
                    messages.error(request, "Ce nom d'utilisateur existe déjà")
                else:
                    # Crée l'utilisateur
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password1
                    )

                    # Envoie email de bienvenue
                    try:
                        from django.core.mail import send_mail
                        send_mail(
                            'Bienvenue sur HandiHelper !',
                            f'Bonjour {username},\n\nVotre compte a été créé avec succès.',
                            'noreply@handihelper.com',
                            [email],
                            fail_silently=True,
                        )
                    except:
                        pass  # Ignore si email échoue

                    # Connecte l'utilisateur
                    login(request, user)
                    messages.success(request, f"Compte créé ! Bienvenue {username} !")
                    return redirect('dashboard')

            except Exception as e:
                messages.error(request, f"Erreur technique: {str(e)}")

    # Passe un formulaire vide pour le template (même si on ne l'utilise pas)
    from .forms import CustomUserCreationForm
    form = CustomUserCreationForm()

    return render(request, 'dashboard/register.html', {'form': form})
def logout_view(request):
    """Déconnexion"""
    from django.contrib.auth import logout
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')


# ========== VUES ARTICLES & RECETTES ==========

@login_required
def articles_view(request):
    """Page liste des articles"""
    articles = Article.objects.filter(statut='publie').order_by('-date_publication')
    categories = CategorieArticle.objects.all()

    categorie_id = request.GET.get('categorie')
    if categorie_id:
        articles = articles.filter(categorie_id=categorie_id)

    return render(request, 'dashboard/articles.html', {
        'articles': articles,
        'categories': categories,
        'categorie_actuelle': categorie_id
    })


@login_required
def article_detail(request, slug):
    """Page détail d'un article"""
    article = get_object_or_404(Article, slug=slug, statut='publie')
    article.vues += 1
    article.save()

    articles_similaires = Article.objects.filter(
        categorie=article.categorie,
        statut='publie'
    ).exclude(id=article.id)[:3]

    return render(request, 'dashboard/article_detail.html', {
        'article': article,
        'articles_similaires': articles_similaires
    })


@login_required
def recettes_view(request):
    """Page liste des recettes"""
    recettes = Recette.objects.all().order_by('-date_creation')

    type_repas = request.GET.get('type_repas')
    difficulte = request.GET.get('difficulte')

    if type_repas:
        recettes = recettes.filter(type_repas=type_repas)
    if difficulte:
        recettes = recettes.filter(difficulte=difficulte)

    return render(request, 'dashboard/recettes.html', {
        'recettes': recettes,
        'types_repas': Recette.TYPE_REPAS_CHOICES,
        'difficultes': Recette.DIFFICULTE_CHOICES,
        'type_actuel': type_repas,
        'difficulte_actuelle': difficulte
    })


@login_required
def recette_detail(request, slug):
    """Page détail d'une recette"""
    recette = get_object_or_404(Recette, slug=slug)
    recette.tentatives += 1
    recette.save()

    return render(request, 'dashboard/recette_detail.html', {
        'recette': recette
    })


@login_required
def ajouter_favori(request, type_obj, id_obj):
    """Ajouter un article/recette aux favoris"""
    if type_obj == 'article':
        obj = get_object_or_404(Article, id=id_obj)
        Favori.objects.get_or_create(
            utilisateur=request.user,
            article=obj
        )
        obj.likes += 1
        obj.save()
        messages.success(request, f"Article '{obj.titre}' ajouté aux favoris !")

    elif type_obj == 'recette':
        obj = get_object_or_404(Recette, id=id_obj)
        Favori.objects.get_or_create(
            utilisateur=request.user,
            recette=obj
        )
        obj.favoris += 1
        obj.save()
        messages.success(request, f"Recette '{obj.nom}' ajoutée aux favoris !")

    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


# ========== PROPOSITIONS ET MODIFICATIONS ==========

@login_required
def proposer_recette(request):
    """Formulaire pour proposer une recette"""
    from .models import PropositionRecette, Recette

    if request.method == 'POST':
        nom = request.POST.get('nom', '').strip()
        description = request.POST.get('description', '').strip()
        type_repas = request.POST.get('type_repas', 'dejeuner')
        temps_preparation = request.POST.get('temps_preparation', '15')
        ingredients = request.POST.get('ingredients', '').strip()
        etapes = request.POST.get('etapes', '').strip()
        adapte_pour = request.POST.get('adapte_pour', '').strip()
        conseils = request.POST.get('conseils', '').strip()

        # Validation
        if not nom or not description or not ingredients or not etapes:
            messages.error(request, " Veuillez remplir tous les champs obligatoires.")
        else:
            try:
                proposition = PropositionRecette.objects.create(
                    utilisateur=request.user,
                    nom=nom,
                    description=description,
                    type_repas=type_repas,
                    temps_preparation=int(temps_preparation),
                    ingredients=ingredients,
                    etapes=etapes,
                    conseils=conseils,
                    adapte_pour=adapte_pour,
                    statut='en_attente'
                )

                messages.success(request, " Votre recette a été proposée ! Elle sera examinée par notre équipe.")
                return redirect('mes_propositions')

            except Exception as e:
                messages.error(request, f" Erreur : {str(e)}")

    # Types de repas pour le formulaire
    types_repas = [
        ('petit_dejeuner', 'Petit déjeuner'),
        ('dejeuner', 'Déjeuner'),
        ('diner', 'Dîner'),
        ('collation', 'Collation'),
        ('dessert', 'Dessert'),
    ]

    return render(request, 'dashboard/proposer_recette.html', {
        'types_repas': types_repas
    })


@login_required
def modifier_article(request, slug):
    """Modifier un article (admin/moderateurs seulement)"""
    from .models import Article, CategorieArticle, HistoriqueModification

    article = get_object_or_404(Article, slug=slug)

    # Vérifier les permissions
    if not (request.user.is_staff or request.user == article.auteur):
        messages.error(request, " Vous n'avez pas la permission de modifier cet article.")
        return redirect('article_detail', slug=slug)

    if request.method == 'POST':
        # Sauvegarder l'ancienne version
        ancien_titre = article.titre
        ancien_contenu = article.contenu[:100]  # Juste un extrait

        # Mettre à jour
        article.titre = request.POST.get('titre', article.titre)
        article.contenu = request.POST.get('contenu', article.contenu)
        article.resume = request.POST.get('resume', article.resume)
        article.temps_lecture = int(request.POST.get('temps_lecture', article.temps_lecture))
        article.niveau = request.POST.get('niveau', article.niveau)

        categorie_id = request.POST.get('categorie')
        if categorie_id:
            try:
                article.categorie = CategorieArticle.objects.get(id=categorie_id)
            except CategorieArticle.DoesNotExist:
                pass

        article.save()

        # Historique
        HistoriqueModification.objects.create(
            article=article,
            utilisateur=request.user,
            type_modification='modification',
            modifications={
                'titre': {'ancien': ancien_titre, 'nouveau': article.titre},
                'contenu': {'ancien': ancien_contenu, 'nouveau': article.contenu[:100]},
            },
            commentaire=request.POST.get('commentaire_modification', '')
        )

        messages.success(request, "Article modifié avec succès !")
        return redirect('article_detail', slug=article.slug)

    # Niveaux pour le formulaire
    niveaux = [
        ('debutant', 'Débutant'),
        ('intermediaire', 'Intermédiaire'),
        ('avance', 'Avancé'),
    ]

    return render(request, 'dashboard/modifier_article.html', {
        'article': article,
        'categories': CategorieArticle.objects.all(),
        'niveaux': niveaux
    })


@login_required
def ajouter_commentaire(request, slug):
    """Ajouter un commentaire à un article"""
    from .models import Article, CommentaireArticle

    article = get_object_or_404(Article, slug=slug, statut='publie')

    if request.method == 'POST':
        contenu = request.POST.get('contenu', '').strip()
        note = request.POST.get('note')

        if contenu:
            CommentaireArticle.objects.create(
                article=article,
                utilisateur=request.user,
                contenu=contenu,
                note=int(note) if note and note.isdigit() and 1 <= int(note) <= 5 else None
            )

            messages.success(request, " Votre commentaire a été ajouté !")
        else:
            messages.error(request, " Le commentaire ne peut pas être vide.")

    return redirect('article_detail', slug=slug)


@login_required
def mes_propositions(request):
    """Voir mes propositions de recettes"""
    from .models import PropositionRecette

    propositions = PropositionRecette.objects.filter(
        utilisateur=request.user
    ).order_by('-date_proposition')

    return render(request, 'dashboard/mes_propositions.html', {
        'propositions': propositions
    })
def landing(request):
    """Vue pour la page d'accueil publique"""
    return render(request, 'dashboard/landing.html')
@login_required
def dashboard(request):
    return render(request, 'dashboard/dashboard.html')

@login_required
def chat(request):
    return render(request, 'dashboard/chat.html')

@login_required
def donateurs(request):
    return render(request, 'dashboard/donateurs.html')