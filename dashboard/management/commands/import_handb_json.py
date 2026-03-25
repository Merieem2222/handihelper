# dashboard/management/commands/import_handb_json.py
import json
from django.core.management.base import BaseCommand
from dashboard.models import FAQJson


class Command(BaseCommand):
    help = 'Importe vos questions depuis Handb.json'

    def handle(self, *args, **options):
        print("🚀 Début de l'importation...")

        try:
            # 1. Ouvrir votre fichier
            with open('Handb.json', 'r', encoding='utf-8') as f:
                data = json.load(f)

            print(f"✅ Fichier JSON chargé. Type: {type(data)}")

            # 2. Votre structure spécifique : dict avec 'module' et 'questions'
            if isinstance(data, dict) and 'questions' in data:
                questions_list = data['questions']
                module_name = data.get('module', 'general')
                print(f"📦 Module trouvé: {module_name}")
                print(f"📊 Nombre de questions: {len(questions_list)}")

                # 3. Nettoyer l'ancienne table (optionnel)
                FAQJson.objects.all().delete()
                print("🧹 Anciennes données effacées")

                # 4. Importer chaque question
                imported_count = 0
                for i, item in enumerate(questions_list):
                    try:
                        # Créer la FAQ dans la base
                        FAQJson.objects.create(
                            id_original=item.get('id', f'FAQ_{i:03d}'),
                            question=item.get('question', ''),
                            reponse=item.get('reponse', item.get('answer', '')),
                            tags=item.get('tags', []),
                            urgence=item.get('urgence', 'normale'),
                            categorie=module_name
                        )
                        imported_count += 1

                    except Exception as e:
                        print(f"⚠️ Erreur sur l'item {i}: {e}")

                print(f"✅ {imported_count} questions importées avec succès!")

                # 5. Vérification rapide
                total_in_db = FAQJson.objects.count()
                print(f"📊 Total dans la base: {total_in_db}")

                if total_in_db > 0:
                    print("🔍 Première question importée:")
                    first = FAQJson.objects.first()
                    print(f"   ID: {first.id_original}")
                    print(f"   Q: {first.question[:50]}...")

            else:
                print("❌ Structure incorrecte. Attendu: {'module':..., 'questions':[...]}")
                print(f"   Clés trouvées: {list(data.keys()) if isinstance(data, dict) else 'N/A'}")

        except FileNotFoundError:
            print("❌ Fichier Handb.json non trouvé!")
            print("💡 Placez-le à la racine du projet, à côté de manage.py")
        except Exception as e:
            print(f"❌ Erreur: {e}")