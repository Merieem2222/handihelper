import json
import os
import re
from django.core.management.base import BaseCommand
from django.db import transaction
from dashboard.models import FAQJson


class Command(BaseCommand):
    help = 'Importe les Q/R depuis Handb.json (version simple sans IA)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='Handb.json',
            help='Chemin vers le fichier JSON'
        )

    def handle(self, *args, **options):
        file_path = options['file']

        self.stdout.write(f"🚀 IMPORTATION SIMPLE DE {file_path}")

        # 1. Vérifier que le fichier existe
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"❌ Fichier {file_path} non trouvé !"))
            self.stdout.write("💡 Placez Handb.json à la racine du projet (à côté de manage.py)")
            return

        # 2. Charger le JSON
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if not isinstance(data, list):
                self.stdout.write(self.style.ERROR("❌ Format JSON invalide. Attendu: liste"))
                return

            self.stdout.write(f"📊 {len(data)} Q/R trouvées dans le fichier")

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Erreur lecture JSON: {e}"))
            return

        # 3. Importer les données (SANS IA)
        imported_count = 0
        skipped_count = 0

        with transaction.atomic():
            # Vider la table existante
            FAQJson.objects.all().delete()
            self.stdout.write("🧹 Table FAQ vidée")

            for i, item in enumerate(data):
                try:
                    # Vérifier les champs requis
                    if not item.get('question') or not item.get('reponse'):
                        skipped_count += 1
                        continue

                    # Extraire l'ID
                    faq_id = item.get('id', f'GEN_{i + 1:04d}')

                    # Nettoyer la réponse
                    reponse_clean = self.clean_reponse(item['reponse'])

                    # Préparer les tags
                    tags = item.get('tags', [])
                    if isinstance(tags, str):
                        tags = [tags]

                    # Extraire les mots-clés pour la recherche
                    search_tokens = self.extract_keywords(item['question'], tags)

                    # Créer l'objet FAQ
                    faq = FAQJson(
                        id_original=faq_id,
                        question=item['question'].strip(),
                        reponse=reponse_clean,
                        tags=tags,
                        urgence=item.get('urgence', 'normale'),
                        search_tokens=search_tokens,
                        # Pas d'embedding pour la version simple
                    )

                    faq.save()
                    imported_count += 1

                    # Progression
                    if (i + 1) % 100 == 0:
                        self.stdout.write(f"📥 {i + 1}/{len(data)} importées...")

                except Exception as e:
                    self.stdout.write(f"⚠️ Erreur sur l'item {i}: {e}")
                    skipped_count += 1

        # 4. Statistiques
        self.stdout.write(self.style.SUCCESS(f"""
        ✅ IMPORTATION TERMINÉE !

        📊 STATISTIQUES :
        • Importées avec succès : {imported_count}
        • Ignorées/erreurs : {skipped_count}
        • Total dans la base : {FAQJson.objects.count()}

        🚀 UTILISATION :
        1. Chatbot disponible à /chat/
        2. {FAQJson.objects.count()} questions prêtes à répondre
        3. Recherche par mots-clés activée
        4. IA non nécessaire pour cette version
        """))

        # 5. Tester quelques questions
        self.stdout.write("\n🔍 TEST RAPIDE :")
        test_questions = [
            "Comment prévenir les escarres ?",
            "calendrier vaccinal",
            "crise sensorielle"
        ]

        for test_q in test_questions:
            matching = FAQJson.objects.filter(search_tokens__icontains=test_q[:10])[:1]
            if matching:
                self.stdout.write(f"   ✅ '{test_q}' → {matching[0].id_original}")

    def clean_reponse(self, reponse):
        """Nettoie et formate la réponse"""
        lines = reponse.split('\n')
        cleaned_lines = []

        for line in lines:
            # Supprimer les lignes entièrement en majuscules (titres)
            if line.strip() and line.strip().isupper():
                cleaned_lines.append(f"**{line.strip()}**")
            else:
                cleaned_lines.append(line)

        return '\n'.join(cleaned_lines)

    def extract_keywords(self, question, tags):
        """Extrait les mots-clés pour la recherche rapide"""
        # Liste de mots vides français
        stop_words = {
            'comment', 'quel', 'quelle', 'quels', 'quelles', 'pourquoi',
            'quand', 'où', 'qui', 'que', 'est-ce', 'ce', 'cet', 'cette',
            'les', 'des', 'un', 'une', 'le', 'la', 'du', 'de', 'à', 'et',
            'ou', 'si', 'sur', 'sous', 'avec', 'pour', 'par', 'dans', 'au',
            'aux', 'en', 'ne', 'pas', 'plus', 'moins', 'très', 'tout', 'tous',
            'toute', 'toutes', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son',
            'sa', 'ses', 'notre', 'nos', 'votre', 'vos', 'leur', 'leurs'
        }

        # Nettoyer la question
        text = question.lower()
        text = re.sub(r'[^\w\s]', ' ', text)

        # Extraire les mots
        words = text.split()

        # Filtrer
        keywords = []
        for word in words:
            word = word.strip()
            if (len(word) > 2 and
                    word not in stop_words and
                    not word.isdigit()):
                keywords.append(word)

        # Ajouter les tags
        if tags:
            for tag in tags:
                if isinstance(tag, str):
                    keywords.append(tag.lower())

        # Dédupliquer et retourner
        return ' '.join(set(keywords))