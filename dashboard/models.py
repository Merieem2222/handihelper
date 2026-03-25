from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import re



class FAQJson(models.Model):
    id_original = models.CharField(max_length=50, unique=True)
    question = models.TextField()
    reponse = models.TextField()
    module = models.CharField(max_length=100, blank=True, null=True)
    tags = models.JSONField(default=list, blank=True)
    urgence = models.CharField(max_length=20, default='normale')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "FAQ JSON"
        verbose_name_plural = "FAQs JSON"
        ordering = ['id_original']
        indexes = [
            models.Index(fields=['module']),
            models.Index(fields=['tags']),
        ]

    def __str__(self):
        return f"{self.id_original}: {self.question[:50]}..."

    def get_keywords(self):
        """Extrait les mots-clés de la question"""
        stop_words = {
            'cette', 'les', 'des', 'un', 'une', 'le', 'la', 'du', 'de', 'à', 'et',
            'ou', 'si', 'sur', 'sous', 'avec', 'pour', 'par', 'dans', 'au',
            'aux', 'en', 'ne', 'pas', 'plus', 'moins', 'très', 'tout', 'tous',
            'toute', 'toutes', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son',
            'sa', 'ses', 'notre', 'nos', 'votre', 'vos', 'leur', 'leurs'
        }

        text = self.question.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        words = text.split()

        keywords = []
        for word in words:
            word = word.strip()
            if (len(word) > 2 and
                    word not in stop_words and
                    not word.isdigit()):
                keywords.append(word)

        if self.tags:
            for tag in self.tags:
                if isinstance(tag, str):
                    keywords.append(tag.lower())

        return ' '.join(set(keywords))


class MaterielDon(models.Model):
    ETAT_CHOICES = [
        ('neuf', 'Neuf'),
        ('bon', 'Bon état'),
        ('usage', 'État d\'usage'),
    ]

    nom = models.CharField(max_length=200)
    description = models.TextField()
    categorie = models.CharField(max_length=100)
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES)
    date_ajout = models.DateTimeField(auto_now_add=True)
    disponible = models.BooleanField(default=True)
    image = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return self.nom


class Conversation(models.Model):
    session_id = models.CharField(max_length=100)
    derniere_activite = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Conversation {self.session_id}"


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    texte = models.TextField()
    est_utilisateur = models.BooleanField(default=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']


class ChatLog(models.Model):
    session_id = models.CharField(max_length=100, verbose_name="ID de session")
    question_utilisateur = models.TextField(verbose_name="Question de l'utilisateur")
    reponse_bot = models.TextField(verbose_name="Réponse du bot")
    faq_trouvee = models.ForeignKey(
        FAQJson,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="FAQ utilisée"
    )
    score_confiance = models.FloatField(default=0.0, verbose_name="Score de confiance")
    source_reponse = models.CharField(
        max_length=50,
        choices=[
            ('mots_cles', 'Mots-clés'),
            ('ia_semantique', 'IA Sémantique'),
            ('fallback', 'Fallback'),
        ],
        verbose_name="Source de la réponse"
    )
    temps_reponse = models.FloatField(verbose_name="Temps de réponse (ms)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")

    class Meta:
        verbose_name = "Log de chat"
        verbose_name_plural = "Logs de chat"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['score_confiance']),
        ]

    def __str__(self):
        return f"Chat {self.session_id} - {self.created_at}"


# ========== NOUVEAUX MODÈLES ==========

class CategorieArticle(models.Model):
    """Catégories pour organiser les articles"""
    nom = models.CharField(max_length=100, unique=True)
    icone = models.CharField(max_length=50, default='fas fa-file-alt')
    couleur = models.CharField(max_length=20, default='#8B5CF6')
    ordre = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Catégorie d'article"
        verbose_name_plural = "Catégories d'articles"
        ordering = ['ordre', 'nom']

    def __str__(self):
        return self.nom


class Article(models.Model):
    """Articles éducatifs pour les mamans"""
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
        ('archive', 'Archivé'),
    ]

    NIVEAU_CHOICES = [
        ('debutant', 'Débutant'),
        ('intermediaire', 'Intermédiaire'),
        ('avance', 'Avancé'),
    ]

    titre = models.CharField(max_length=200, verbose_name="Titre de l'article")
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    contenu = models.TextField(verbose_name="Contenu détaillé")
    resume = models.TextField(max_length=500, verbose_name="Résumé court", blank=True)

    # Image - utilisera vos fichiers image1, image2, etc.
    image_nom = models.CharField(
        max_length=100,
        verbose_name="Nom de l'image",
        help_text="Ex: image1.jpg, image2.png, etc. Depuis le dossier img/"
    )

    categorie = models.ForeignKey(
        CategorieArticle,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Catégorie"
    )
    auteur = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Auteur"
    )

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='publie'
    )
    niveau = models.CharField(
        max_length=20,
        choices=NIVEAU_CHOICES,
        default='debutant',
        verbose_name="Niveau de difficulté"
    )

    temps_lecture = models.IntegerField(
        default=5,
        verbose_name="Temps de lecture (minutes)"
    )

    # Métriques d'engagement
    vues = models.IntegerField(default=0, verbose_name="Nombre de vues")
    likes = models.IntegerField(default=0, verbose_name="Nombre de likes")

    mots_cles = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Mots-clés (séparés par des virgules)"
    )

    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    date_publication = models.DateTimeField(auto_now=True, verbose_name="Date de publication")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        ordering = ['-date_publication']
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['categorie']),
            models.Index(fields=['date_publication']),
            models.Index(fields=['niveau']),
        ]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        super().save(*args, **kwargs)

    def get_image_url(self):
        """Retourne l'URL complète de l'image"""
        if self.image_nom:
            return f"/media/{self.image_nom}"
        return "/static/dashboard/images/default-article.jpg"

    def get_mots_cles_list(self):
        """Retourne les mots-clés sous forme de liste"""
        if self.mots_cles:
            return [mot.strip() for mot in self.mots_cles.split(',')]
        return []


class Recette(models.Model):
    """Recettes alimentaires adaptées pour enfants handicapés"""
    TYPE_REPAS_CHOICES = [
        ('petit_dejeuner', 'Petit déjeuner'),
        ('dejeuner', 'Déjeuner'),
        ('diner', 'Dîner'),
        ('collation', 'Collation'),
        ('dessert', 'Dessert'),
    ]

    DIFFICULTE_CHOICES = [
        ('facile', 'Facile'),
        ('moyen', 'Moyen'),
        ('difficile', 'Difficile'),
    ]

    nom = models.CharField(max_length=200, verbose_name="Nom de la recette")
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    description = models.TextField(verbose_name="Description de la recette")

    # Image - utilisera vos fichiers recette1, recette2, etc.
    image_nom = models.CharField(
        max_length=100,
        verbose_name="Nom de l'image",
        help_text="Ex: recette1.jpg, recette2.png, etc. Depuis le dossier img/"
    )

    type_repas = models.CharField(
        max_length=20,
        choices=TYPE_REPAS_CHOICES,
        default='dejeuner',
        verbose_name="Type de repas"
    )

    difficulte = models.CharField(
        max_length=20,
        choices=DIFFICULTE_CHOICES,
        default='facile',
        verbose_name="Difficulté"
    )

    temps_preparation = models.IntegerField(
        verbose_name="Temps de préparation (minutes)"
    )
    temps_cuisson = models.IntegerField(
        default=0,
        verbose_name="Temps de cuisson (minutes)"
    )

    nombre_personnes = models.IntegerField(
        default=2,
        verbose_name="Nombre de personnes"
    )

    ingredients = models.TextField(
        verbose_name="Liste des ingrédients",
        help_text="Un ingrédient par ligne"
    )

    etapes = models.TextField(
        verbose_name="Étapes de préparation",
        help_text="Une étape par ligne"
    )

    conseils = models.TextField(
        blank=True,
        verbose_name="Conseils et astuces"
    )

    adapte_pour = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Adapté pour",
        help_text="Ex: Difficulté à avaler, allergies, etc."
    )

    # Métriques
    favoris = models.IntegerField(default=0, verbose_name="Nombre de favoris")
    tentatives = models.IntegerField(default=0, verbose_name="Nombre de tentatives")

    auteur = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Auteur"
    )

    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")

    class Meta:
        verbose_name = "Recette"
        verbose_name_plural = "Recettes"
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['type_repas']),
            models.Index(fields=['difficulte']),
            models.Index(fields=['temps_preparation']),
        ]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)

    def get_image_url(self):
        """Retourne l'URL complète de l'image"""
        if self.image_nom:
            return f"/media/{self.image_nom}"
        return "/static/dashboard/images/default-recette.jpg"

    def get_temps_total(self):
        """Retourne le temps total de préparation"""
        return self.temps_preparation + self.temps_cuisson

    def get_ingredients_list(self):
        """Retourne les ingrédients sous forme de liste"""
        return [ing.strip() for ing in self.ingredients.split('\n') if ing.strip()]

    def get_etapes_list(self):
        """Retourne les étapes sous forme de liste"""
        return [etape.strip() for etape in self.etapes.split('\n') if etape.strip()]


class Favori(models.Model):
    """Favoris des utilisateurs (articles et recettes)"""
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Article")
    recette = models.ForeignKey(Recette, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Recette")
    date_ajout = models.DateTimeField(auto_now_add=True, verbose_name="Date d'ajout")

    class Meta:
        verbose_name = "Favori"
        verbose_name_plural = "Favoris"
        unique_together = ['utilisateur', 'article', 'recette']
        ordering = ['-date_ajout']

    def __str__(self):
        if self.article:
            return f"{self.utilisateur} aime {self.article}"
        elif self.recette:
            return f"{self.utilisateur} aime {self.recette}"
        return f"Favori {self.id}"


class Commentaire(models.Model):
    """Commentaires sur les articles et recettes"""
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Article")
    recette = models.ForeignKey(Recette, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Recette")
    contenu = models.TextField(verbose_name="Contenu du commentaire")
    note = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)],
        null=True,
        blank=True,
        verbose_name="Note (1-5)"
    )
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    approuve = models.BooleanField(default=True, verbose_name="Commentaire approuvé")

    class Meta:
        verbose_name = "Commentaire"
        verbose_name_plural = "Commentaires"
        ordering = ['-date_creation']

    def __str__(self):
        if self.article:
            return f"Commentaire sur {self.article}"
        elif self.recette:
            return f"Commentaire sur {self.recette}"
        return f"Commentaire {self.id}"


class ProgressionUtilisateur(models.Model):
    """Suivi de la progression des utilisateurs"""
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    points = models.IntegerField(default=0, verbose_name="Points totaux")
    niveau = models.IntegerField(default=1, verbose_name="Niveau actuel")
    articles_lus = models.ManyToManyField(Article, blank=True, verbose_name="Articles lus")
    recettes_essayees = models.ManyToManyField(Recette, blank=True, verbose_name="Recettes essayées")
    badges = models.JSONField(default=list, blank=True, verbose_name="Badges obtenus")
    date_derniere_activite = models.DateTimeField(auto_now=True, verbose_name="Dernière activité")

    class Meta:
        verbose_name = "Progression utilisateur"
        verbose_name_plural = "Progressions utilisateurs"

    def __str__(self):
        return f"Progression de {self.utilisateur}"

    def ajouter_points(self, points):
        """Ajoute des points et met à jour le niveau"""
        self.points += points
        self.niveau = min(10, self.points // 100 + 1)  # Niveau max 10
        self.save()

    def ajouter_badge(self, nom_badge, icone):
        """Ajoute un badge à l'utilisateur"""
        if nom_badge not in [b['nom'] for b in self.badges]:
            self.badges.append({'nom': nom_badge, 'icone': icone, 'date': str(models.DateTimeField(auto_now_add=True))})
            self.save()



class PropositionRecette(models.Model):
    """Proposition de recette par les utilisateurs"""
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('approuve', 'Approuvé'),
        ('rejete', 'Rejeté'),
    ]

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    nom = models.CharField(max_length=200, verbose_name="Nom de la recette")
    description = models.TextField(verbose_name="Description")

    # Image optionnelle
    image_nom = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Nom de l'image (optionnel)",
        help_text="Ex: ma_recette.jpg"
    )

    type_repas = models.CharField(
        max_length=20,
        default='dejeuner',
        verbose_name="Type de repas"
    )

    temps_preparation = models.IntegerField(verbose_name="Temps de préparation (minutes)")
    ingredients = models.TextField(verbose_name="Liste des ingrédients")
    etapes = models.TextField(verbose_name="Étapes de préparation")
    conseils = models.TextField(blank=True, verbose_name="Conseils supplémentaires")

    adapte_pour = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Adapté pour (handicap spécifique)"
    )

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='en_attente',
        verbose_name="Statut de la proposition"
    )

    commentaire_admin = models.TextField(
        blank=True,
        verbose_name="Commentaire de l'administrateur"
    )

    date_proposition = models.DateTimeField(auto_now_add=True, verbose_name="Date de proposition")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")

    class Meta:
        verbose_name = "Proposition de recette"
        verbose_name_plural = "Propositions de recettes"
        ordering = ['-date_proposition']

    def __str__(self):
        return f"{self.nom} - {self.utilisateur.username}"


class CommentaireArticle(models.Model):
    """Commentaires sur les articles"""
    article = models.ForeignKey('Article', on_delete=models.CASCADE, related_name='commentaires')
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    contenu = models.TextField(verbose_name="Commentaire")

    # Note optionnelle (1-5 étoiles)
    note = models.IntegerField(
        choices=[(i, '★' * i) for i in range(1, 6)],
        null=True,
        blank=True,
        verbose_name="Note (optionnelle)"
    )

    approuve = models.BooleanField(default=True, verbose_name="Commentaire approuvé")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Commentaire d'article"
        verbose_name_plural = "Commentaires d'articles"
        ordering = ['-date_creation']

    def __str__(self):
        return f"Commentaire de {self.utilisateur} sur {self.article.titre[:30]}..."


class HistoriqueModification(models.Model):
    """Historique des modifications d'articles"""
    TYPE_MODIFICATION = [
        ('creation', 'Création'),
        ('modification', 'Modification'),
        ('suppression', 'Suppression'),
    ]

    article = models.ForeignKey('Article', on_delete=models.CASCADE, related_name='historique')
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    type_modification = models.CharField(max_length=20, choices=TYPE_MODIFICATION)

    # Ce qui a été modifié (JSON)
    modifications = models.JSONField(default=dict, verbose_name="Détails des modifications")

    date_modification = models.DateTimeField(auto_now_add=True)
    commentaire = models.TextField(blank=True, verbose_name="Commentaire sur la modification")

    class Meta:
        verbose_name = "Historique de modification"
        verbose_name_plural = "Historiques de modifications"
        ordering = ['-date_modification']

    def __str__(self):
        return f"{self.get_type_modification_display()} - {self.article.titre[:30]}..."