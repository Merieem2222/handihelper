import sqlite3
import os
from django.core.management.base import BaseCommand
from dashboard.models import FAQ


class Command(BaseCommand):
    help = 'Importe les questions/réponses depuis votre base SQL'

    def handle(self, *args, **options):
        self.stdout.write("🔍 Début de l'importation...")

        try:
            # 1. VIDER la table FAQ existante
            FAQ.objects.all().delete()
            self.stdout.write("✅ Table FAQ vidée")

            # 2. Ajouter des données de TEST (en attendant votre fichier SQL)
            questions_test = [
                {
                    'question': 'Quel est le calendrier vaccinal adapté ?',
                    'reponse': 'Le calendrier vaccinal standard avec suivi pédiatrique personnalisé.',
                    'module': 'sante',
                    'tags': ['vaccins', 'sante']
                },
                {
                    'question': 'Comment stimuler la motricité fine ?',
                    'reponse': 'Activités avec pâte à modeler, perles à enfiler, dessin aux doigts.',
                    'module': 'activites',
                    'tags': ['motricite', 'activites']
                },
                {
                    'question': 'Quelles aides financières disponibles ?',
                    'reponse': 'AEEH, PCH, compléments selon le niveau de handicap.',
                    'module': 'aides_financieres',
                    'tags': ['aides', 'argent']
                }
            ]

            # 3. Créer les entrées
            for q in questions_test:
                FAQ.objects.create(
                    question=q['question'],
                    reponse=q['reponse'],
                    module=q['module'],
                    tags=q['tags']
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f'{FAQ.objects.count()} questions de test créées !\n'
                    f'💡 Pour importer votre vrai fichier SQL, modifiez ce script.'
                )
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f' Erreur : {e}'))