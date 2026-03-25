import json
import os


def analyser_json():
    """Analyse la structure de votre fichier Handb.json"""
    try:
        with open('Handb.json', 'r', encoding='utf-8') as f:
            data = f.read()

        print(" ANALYSE DU FICHIER Handb.json")
        print("=" * 50)

        # Essayer de parser comme liste
        try:
            data_list = json.loads(data)
            if isinstance(data_list, list):
                print("Format : LISTE")
                print(f"   Nombre d'éléments : {len(data_list)}")
                if data_list:
                    print(f"   Premier élément : {json.dumps(data_list[0], indent=2)[:200]}...")
                return 'list'
        except:
            pass

        # Essayer de parser comme objet/dictionnaire
        try:
            data_dict = json.loads(data)
            if isinstance(data_dict, dict):
                print(" Format : DICTIONNAIRE/OBJET")
                print(f"   Clés disponibles : {list(data_dict.keys())}")

                # Chercher la clé qui contient les FAQs
                for key, value in data_dict.items():
                    if isinstance(value, list):
                        print(f"   → Clé '{key}' contient une liste de {len(value)} éléments")
                        if value:
                            print(f"     Exemple : {json.dumps(value[0], indent=2)[:200]}...")

                return 'dict'
        except Exception as e:
            print(f" Format JSON invalide : {e}")
            return 'invalid'

    except FileNotFoundError:
        print(" Fichier Handb.json non trouvé")
        print(" Placez-le à côté de manage.py")
        return None


if __name__ == "__main__":
    analyser_json()