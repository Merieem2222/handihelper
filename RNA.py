# ============================================================================
# ANALYSE DES DONNÉES RNA - ASSOCIATIONS DE PARIS
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Pour l'application interactive
import ipywidgets as widgets
from ipywidgets import interact, interact_manual
from IPython.display import display, HTML

# Configuration des graphiques
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# ============================================================================
# 1. CHARGEMENT ET PREPARATION DES DONNEES
# ============================================================================

print("=" * 70)
print("CHARGEMENT ET PREPARATION DES DONNEES")
print("=" * 70)

# Chargement du fichier CSV
# Note: Le fichier utilise le séparateur ';' et l'encodage 'utf-8'
df = pd.read_csv('rna_import_20250901_dpt_75.csv', sep=';', encoding='utf-8')

# Afficher les premières lignes et informations générales
print(f"\nDimensions du dataset : {df.shape[0]} lignes × {df.shape[1]} colonnes")
print(f"\nColonnes disponibles :")
for i, col in enumerate(df.columns, 1):
    print(f"{i:2}. {col}")

print("\n" + "=" * 70)
print("PREMIERES LIGNES DU DATASET :")
print("=" * 70)
print(df.head())

print("\n" + "=" * 70)
print("INFORMATIONS SUR LES DONNEES :")
print("=" * 70)
print(df.info())

# ============================================================================
# 2. NETTOYAGE ET PREPARATION DES DONNEES
# ============================================================================

print("\n" + "=" * 70)
print("NETTOYAGE ET PREPARATION DES DONNEES")
print("=" * 70)

# Copie du dataframe pour manipulation
df_clean = df.copy()

# Renommer les colonnes pour plus de clarté
column_mapping = {
    'id': 'id_association',
    'id_ex': 'id_externe',
    'siret': 'siret',
    'gestion': 'code_gestion',
    'date_creat': 'date_creation',
    'date_publi': 'date_publication',
    'nature': 'nature_juridique',
    'groupement': 'type_groupement',
    'titre': 'nom_association',
    'objet': 'objet',
    'objet_social1': 'code_objet1',
    'objet_social2': 'code_objet2',
    'adr1': 'adresse_ligne1',
    'adr2': 'adresse_ligne2',
    'adr3': 'adresse_ligne3',
    'adrs_codepostal': 'code_postal',
    'libcom': 'commune',
    'dir_civilite': 'civilite_dirigeant',
    'siteweb': 'site_web',
    'observation': 'observations',
    'position': 'statut',
    'rup_mi': 'rup_mi',
    'maj_time': 'date_maj'
}

df_clean = df_clean.rename(columns=column_mapping)

# Convertir les dates
print("\nConversion des dates...")
df_clean['date_creation'] = pd.to_datetime(df_clean['date_creation'], errors='coerce')
df_clean['date_publication'] = pd.to_datetime(df_clean['date_publication'], errors='coerce')
df_clean['date_maj'] = pd.to_datetime(df_clean['date_maj'], errors='coerce')

# Extraire l'année de création
df_clean['annee_creation'] = df_clean['date_creation'].dt.year

# Nettoyer les codes postaux
df_clean['code_postal'] = df_clean['code_postal'].astype(str).str.strip()
df_clean['code_postal'] = df_clean['code_postal'].str.replace('75000', '75001')

# Standardiser les valeurs pour 'statut'
statut_mapping = {
    'A': 'Active',
    'D': 'Dissoute',
    'R': 'Radiée'
}
df_clean['statut_libelle'] = df_clean['statut'].map(statut_mapping)

# Standardiser le type de groupement
groupement_mapping = {
    'S': 'Simple',
    'U': 'Union',
    'F': 'Fédération'
}
df_clean['type_groupement_libelle'] = df_clean['type_groupement'].map(groupement_mapping)

# Standardiser la nature juridique
nature_mapping = {
    'D': 'Déclarée',
    'R': 'Reconnue d\'utilité publique'
}
df_clean['nature_juridique_libelle'] = df_clean['nature_juridique'].map(nature_mapping)

print(f"Données nettoyées : {df_clean.shape[0]} associations")

# ============================================================================
# 3. ANALYSE EXPLORATOIRE
# ============================================================================

print("\n" + "=" * 70)
print("ANALYSE EXPLORATOIRE DES DONNEES")
print("=" * 70)

# 3.1 Distribution des statuts
print("\n1. DISTRIBUTION DES STATUTS :")
statut_counts = df_clean['statut_libelle'].value_counts()
print(statut_counts)

# 3.2 Distribution par année de création
print("\n2. DISTRIBUTION PAR ANNEE DE CREATION :")
# Filtrer les années valides
annees_valides = df_clean[df_clean['annee_creation'].between(1800, 2025)]['annee_creation']
print(f"Période : {annees_valides.min()} - {annees_valides.max()}")
print(f"Nombre d'associations créées par décennie :")

# Calcul par décennie
df_clean['decennie_creation'] = (df_clean['annee_creation'] // 10) * 10
decennie_counts = df_clean[df_clean['decennie_creation'] >= 1900]['decennie_creation'].value_counts().sort_index()
for dec, count in decennie_counts.items():
    print(f"  {dec}-{dec + 9} : {count} associations")

# 3.3 Distribution par arrondissement
print("\n3. DISTRIBUTION PAR ARRONDISSEMENT DE PARIS :")
# Extraire l'arrondissement du code postal
df_clean['arrondissement'] = df_clean['code_postal'].str.extract(r'(\d{3})$')
df_clean['arrondissement'] = df_clean['arrondissement'].str.replace('750', '').str.strip()

arrondissement_counts = df_clean['arrondissement'].value_counts().sort_index()
print(arrondissement_counts.head(20))

# 3.4 Types de groupements
print("\n4. TYPES DE GROUPEMENTS :")
groupement_counts = df_clean['type_groupement_libelle'].value_counts()
print(groupement_counts)

# ============================================================================
# 4. VISUALISATIONS
# ============================================================================

print("\n" + "=" * 70)
print("CREATION DES VISUALISATIONS")
print("=" * 70)

# Créer un tableau de bord de visualisations
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
fig.suptitle('ANALYSE DES ASSOCIATIONS DE PARIS - RNA', fontsize=16, fontweight='bold')

# 1. Distribution des statuts
ax1 = axes[0, 0]
statut_counts.plot(kind='bar', ax=ax1, color=['green', 'red', 'orange'])
ax1.set_title('Distribution des statuts des associations')
ax1.set_xlabel('Statut')
ax1.set_ylabel('Nombre d\'associations')
ax1.tick_params(axis='x', rotation=0)

# 2. Distribution par arrondissement (top 10)
ax2 = axes[0, 1]
top_arrondissements = arrondissement_counts.head(10)
top_arrondissements.plot(kind='bar', ax=ax2)
ax2.set_title('Top 10 des arrondissements par nombre d\'associations')
ax2.set_xlabel('Arrondissement')
ax2.set_ylabel('Nombre d\'associations')

# 3. Types de groupements
ax3 = axes[0, 2]
groupement_counts.plot(kind='pie', ax=ax3, autopct='%1.1f%%', startangle=90)
ax3.set_title('Répartition des types de groupements')
ax3.set_ylabel('')

# 4. Évolution des créations par décennie (à partir de 1900)
ax4 = axes[1, 0]
decennie_counts.plot(kind='line', marker='o', ax=ax4, linewidth=2)
ax4.set_title('Créations d\'associations par décennie')
ax4.set_xlabel('Décennie')
ax4.set_ylabel('Nombre de créations')
ax4.grid(True, alpha=0.3)

# 5. Nature juridique
ax5 = axes[1, 1]
nature_counts = df_clean['nature_juridique_libelle'].value_counts()
nature_counts.plot(kind='barh', ax=ax5)
ax5.set_title('Répartition par nature juridique')
ax5.set_xlabel('Nombre d\'associations')

# 6. Année de création (distribution)
ax6 = axes[1, 2]
annees_valides.hist(bins=50, ax=ax6, edgecolor='black', alpha=0.7)
ax6.set_title('Distribution des années de création')
ax6.set_xlabel('Année')
ax6.set_ylabel('Nombre d\'associations')
ax6.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('analyse_associations_paris.png', dpi=150, bbox_inches='tight')
plt.show()

# ============================================================================
# 5. ANALYSE DES OBJETS DES ASSOCIATIONS
# ============================================================================

print("\n" + "=" * 70)
print("ANALYSE DES OBJETS DES ASSOCIATIONS")
print("=" * 70)

# Analyser les objets les plus courants
print("\nAnalyse des objets des associations...")

# Créer une liste de tous les objets
all_objets = ' '.join(df_clean['objet'].dropna().astype(str)).lower()

# Liste des mots-clés à rechercher
keywords = [
    'sport', 'culture', 'éducation', 'social', 'religieux',
    'musique', 'théâtre', 'art', 'jeunesse', 'famille',
    'catholique', 'professionnel', 'études', 'patronage',
    'amicale', 'anciens combattants', 'solidarité', 'charité'
]

print("\nFréquence des mots-clés dans les objets d'associations :")
for keyword in keywords:
    count = all_objets.count(keyword.lower())
    if count > 0:
        print(f"  {keyword.title()} : {count} occurrences")

# ============================================================================
# 6. ANALYSE TEMPORELLE DETAILLEE
# ============================================================================

print("\n" + "=" * 70)
print("ANALYSE TEMPORELLE DETAILLEE")
print("=" * 70)


# Créer une analyse par période historique
def analyser_periode_historique(df):
    """Analyser les associations par période historique"""
    conditions = [
        (df['annee_creation'] < 1900, 'Avant 1900'),
        (df['annee_creation'].between(1900, 1918), '1900-1918 (Avant WWI)'),
        (df['annee_creation'].between(1919, 1939), '1919-1939 (Entre-deux-guerres)'),
        (df['annee_creation'].between(1940, 1945), '1940-1945 (WWII)'),
        (df['annee_creation'].between(1946, 1968), '1946-1968 (Après-guerre)'),
        (df['annee_creation'].between(1969, 1989), '1969-1989 (Trente Glorieuses)'),
        (df['annee_creation'] >= 1990, '1990 et après')
    ]

    df['periode_historique'] = pd.cut(
        df['annee_creation'],
        bins=[-np.inf, 1899, 1918, 1939, 1945, 1968, 1989, np.inf],
        labels=['Avant 1900', '1900-1918', '1919-1939', '1940-1945',
                '1946-1968', '1969-1989', '1990+']
    )

    return df['periode_historique'].value_counts().sort_index()


periode_counts = analyser_periode_historique(df_clean)
print("\nRépartition par période historique :")
print(periode_counts)

# Visualisation des périodes historiques
plt.figure(figsize=(12, 6))
periode_counts.plot(kind='bar', color='steelblue')
plt.title('Répartition des associations par période historique')
plt.xlabel('Période historique')
plt.ylabel('Nombre d\'associations')
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('periode_historique_associations.png', dpi=150)
plt.show()

# ============================================================================
# AMÉLIORATION DE L'APPLICATION INTERACTIVE
# ============================================================================

print("\n" + "=" * 70)
print("VERSION AMÉLIORÉE - APPLICATION INTERACTIVE")
print("=" * 70)


class ApplicationRNAAmelioree:
    """Application interactive améliorée"""

    def __init__(self, df):
        self.df = df
        print(" Application interactive initialisée")
        print("   Tapez 'help' pour voir les commandes disponibles")
        self.lancer_menu()

    def lancer_menu(self):
        """Menu principal interactif"""
        while True:
            print("\n" + "=" * 50)
            print("MENU PRINCIPAL - ANALYSE RNA")
            print("=" * 50)
            print("1. Statistiques générales")
            print("2. Rechercher par nom")
            print("3. Filtrer par arrondissement")
            print("4. Analyser par thématique")
            print("5. Exporter des données")
            print("6. Quitter")
            print("=" * 50)

            choix = input("\nVotre choix (1-6) : ").strip()

            if choix == '1':
                self.afficher_statistiques()
            elif choix == '2':
                self.rechercher_par_nom()
            elif choix == '3':
                self.filtrer_arrondissement()
            elif choix == '4':
                self.analyser_thematique()
            elif choix == '5':
                self.exporter_donnees()
            elif choix == '6':
                print("\n Au revoir !")
                break
            else:
                print(" Choix invalide. Veuillez choisir 1-6.")

    def afficher_statistiques(self):
        """Afficher les statistiques principales"""
        print("\n STATISTIQUES PRINCIPALES :")
        print(f"   • Total associations : {len(self.df):,}")
        print(f"   • Actives : {len(self.df[self.df['position'] == 'A']):,}")
        print(f"   • Dissoutes : {len(self.df[self.df['position'] == 'D']):,}")

        # Arrondissements
        print("\n TOP 5 ARRONDISSEMENTS :")
        self.df['arrond'] = self.df['adrs_codepostal'].astype(str).str[-3:]
        top_arrond = self.df['arrond'].value_counts().head(5)
        for arr, count in top_arrond.items():
            print(f"   • {arr}e : {count:,} associations")

    def rechercher_par_nom(self):
        """Rechercher des associations par nom"""
        terme = input("\n Nom ou mot-clé à rechercher : ").strip()
        if terme:
            resultats = self.df[self.df['titre'].str.contains(terme, case=False, na=False)]
            print(f"\n {len(resultats)} résultat(s) trouvé(s) :")

            if len(resultats) > 0:
                for i, (_, row) in enumerate(resultats.head(10).iterrows(), 1):
                    print(f"\n{i}. {row['titre'][:60]}...")
                    if 'objet' in row and pd.notna(row['objet']):
                        print(f"   Objet : {str(row['objet'])[:80]}...")
                    if 'adrs_codepostal' in row:
                        print(f"   Code postal : {row['adrs_codepostal']}")
        else:
            print(" Veuillez entrer un terme de recherche")

    def filtrer_arrondissement(self):
        """Filtrer par arrondissement"""
        arrond = input("\n Numéro d'arrondissement (ex: 16) : ").strip()
        if arrond:
            arrond_complet = f"750{arrond.zfill(2)}"
            resultats = self.df[self.df['adrs_codepostal'] == int(arrond_complet)]
            print(f"\n {len(resultats)} association(s) dans le {arrond}e arrondissement")

            if len(resultats) > 0:
                print("\n Exemples :")
                for i, (_, row) in enumerate(resultats.head(5).iterrows(), 1):
                    print(f"{i}. {row['titre'][:60]}...")
        else:
            print(" Veuillez entrer un numéro d'arrondissement")

    def analyser_thematique(self):
        """Analyser par thématique"""
        print("\n THÉMATIQUES DISPONIBLES :")
        print("1. Sport")
        print("2. Culture")
        print("3. Musique")
        print("4. Théâtre")
        print("5. Art")
        print("6. Social")

        choix_thematique = input("\nChoisissez une thématique (1-6) : ").strip()

        thematiques = {
            '1': 'sport', '2': 'culture', '3': 'musique',
            '4': 'théâtre', '5': 'art', '6': 'social'
        }

        if choix_thematique in thematiques:
            thematique = thematiques[choix_thematique]
            resultats = self.df[self.df['objet'].str.contains(thematique, case=False, na=False)]
            print(f"\n {len(resultats)} association(s) dans la thématique '{thematique}'")

            if len(resultats) > 0:
                print("\n Exemples :")
                for i, (_, row) in enumerate(resultats.head(5).iterrows(), 1):
                    print(f"{i}. {row['titre'][:60]}...")
        else:
            print(" Choix invalide")

    def exporter_donnees(self):
        """Exporter des données filtrées"""
        print("\n EXPORT DE DONNÉES :")
        print("1. Exporter toutes les associations actives")
        print("2. Exporter par arrondissement")
        print("3. Exporter par thématique")

        choix_export = input("\nChoisissez une option (1-3) : ").strip()

        if choix_export == '1':
            df_export = self.df[self.df['position'] == 'A']
            filename = 'associations_actives.csv'
        elif choix_export == '2':
            arrond = input("Numéro d'arrondissement : ").strip()
            arrond_complet = f"750{arrond.zfill(2)}"
            df_export = self.df[self.df['adrs_codepostal'] == int(arrond_complet)]
            filename = f'associations_arrondissement_{arrond}.csv'
        elif choix_export == '3':
            thematique = input("Thématique (ex: sport, culture) : ").strip()
            df_export = self.df[self.df['objet'].str.contains(thematique, case=False, na=False)]
            filename = f'associations_thematique_{thematique}.csv'
        else:
            print(" Choix invalide")
            return

        df_export.to_csv(filename, index=False, encoding='utf-8')
        print(f" Données exportées dans '{filename}' ({len(df_export)} associations)")


# Lancer l'application améliorée
print("\n LANCEMENT DE L'APPLICATION AMÉLIORÉE...")
app_ameliorée = ApplicationRNAAmelioree(df)

print("\n" + "=" * 70)
print("ANALYSE COMPLÈTE - TOUT EST TERMINÉ ! 🎉")
print("=" * 70)
# ============================================================================
# 8. ANALYSE AVANCÉE ET RAPPORT
# ============================================================================

print("\n" + "=" * 70)
print("ANALYSE AVANCÉE ET GÉNÉRATION DE RAPPORT")
print("=" * 70)


def generer_rapport_complet(df):
    """Générer un rapport complet d'analyse"""

    rapport = []
    rapport.append("=" * 70)
    rapport.append("RAPPORT COMPLET D'ANALYSE DES ASSOCIATIONS RNA DE PARIS")
    rapport.append("=" * 70)

    # 1. Données générales
    rapport.append(f"\n1.  DONNÉES GÉNÉRALES")
    rapport.append(f"   • Nombre total d'associations : {len(df)}")
    rapport.append(f"   • Période couverte : {df['annee_creation'].min()} - {df['annee_creation'].max()}")
    rapport.append(f"   • Associations actives : {len(df[df['statut_libelle'] == 'Active'])}")
    rapport.append(f"   • Associations dissoutes : {len(df[df['statut_libelle'] == 'Dissoute'])}")

    # 2. Répartition géographique
    rapport.append(f"\n2. RÉPARTITION GÉOGRAPHIQUE")
    top_5_arrondissements = df['arrondissement'].value_counts().head(5)
    for i, (arrond, count) in enumerate(top_5_arrondissements.items(), 1):
        rapport.append(f"   {i}. {arrond}e arrondissement : {count} associations")

    # 3. Évolution temporelle
    rapport.append(f"\n3.  ÉVOLUTION TEMPORELLE")
    creation_par_siecle = df['annee_creation'] // 100
    for siecle, count in creation_par_siecle.value_counts().sort_index().items():
        if siecle >= 18:  # À partir du 18e siècle
            rapport.append(f"   • {siecle}00s : {count} associations")

    # 4. Types d'associations
    rapport.append(f"\n4.  TYPES D'ASSOCIATIONS")
    rapport.append(f"   • Associations simples : {len(df[df['type_groupement'] == 'S'])}")
    rapport.append(f"   • Unions d'associations : {len(df[df['type_groupement'] == 'U'])}")
    rapport.append(f"   • Fédérations : {len(df[df['type_groupement'] == 'F'])}")

    # 5. Associations particulières
    rapport.append(f"\n5.  ASSOCIATIONS REMARQUABLES")

    # Plus ancienne
    plus_ancienne = df.nsmallest(1, 'annee_creation').iloc[0]
    rapport.append(
        f"   • Plus ancienne : {plus_ancienne['nom_association'][:60]}... ({int(plus_ancienne['annee_creation'])})")

    # Associations avec "Sport" dans l'objet
    associations_sport = df[df['objet'].astype(str).str.lower().str.contains('sport', na=False)]
    rapport.append(f"   • Associations sportives : {len(associations_sport)}")

    # Associations avec "Culture" dans l'objet
    associations_culture = df[df['objet'].astype(str).str.lower().str.contains('culture', na=False)]
    rapport.append(f"   • Associations culturelles : {len(associations_culture)}")

    # 6. Analyse des objets
    rapport.append(f"\n6.  ANALYSE THÉMATIQUE DES OBJETS")

    mots_cles = ['éducation', 'social', 'religieux', 'art', 'jeunesse', 'famille', 'patronage']
    for mot in mots_cles:
        count = len(df[df['objet'].astype(str).str.lower().str.contains(mot, na=False)])
        if count > 0:
            rapport.append(f"   • {mot.capitalize()} : {count} associations")

    rapport.append("\n" + "=" * 70)
    rapport.append("FIN DU RAPPORT")
    rapport.append("=" * 70)

    return "\n".join(rapport)


# Générer et afficher le rapport
rapport_complet = generer_rapport_complet(df_clean)
print(rapport_complet)

# Sauvegarder le rapport dans un fichier
with open('rapport_analyse_associations_paris.txt', 'w', encoding='utf-8') as f:
    f.write(rapport_complet)
print("\n Rapport sauvegardé dans 'rapport_analyse_associations_paris.txt'")

# ============================================================================
# 9. LANCER L'APPLICATION INTERACTIVE
# ============================================================================

print("\n" + "=" * 70)
print("LANCEMENT DE L'APPLICATION INTERACTIVE AMÉLIORÉE")
print("=" * 70)

# Lancer l'application améliorée
print("\n🚀 LANCEMENT DE L'APPLICATION AMÉLIORÉE...")
app_ameliorée = ApplicationRNAAmelioree(df_clean)

# ============================================================================
# 10. EXPORT DES DONNÉES ET CONCLUSION
# ============================================================================

print("\n" + "=" * 70)
print("EXPORT DES DONNÉES ET SYNTHÈSE")
print("=" * 70)

# Exporter les données nettoyées
df_export = df_clean[[
    'id_association', 'nom_association', 'objet', 'annee_creation',
    'arrondissement', 'statut_libelle', 'type_groupement_libelle',
    'nature_juridique_libelle', 'code_postal', 'commune'
]]

# Sauvegarder en CSV
df_export.to_csv('associations_paris_nettoyees.csv', index=False, encoding='utf-8')
print(" Données nettoyées exportées dans 'associations_paris_nettoyees.csv'")

# Statistiques finales
print("\n" + "=" * 70)
print("SYNTHÈSE FINALE DE L'ANALYSE")
print("=" * 70)

print(f"""
SYNTHÈSE DES RÉSULTATS :

1. VOLUME DE DONNÉES :
   • {len(df)} associations analysées
   • Période : {int(df_clean['annee_creation'].min())} - {int(df_clean['annee_creation'].max())}

2. ÉTAT DES ASSOCIATIONS :
   • Actives : {len(df_clean[df_clean['statut_libelle'] == 'Active']):,}
   • Dissoutes : {len(df_clean[df_clean['statut_libelle'] == 'Dissoute']):,}
   • Radiées : {len(df_clean[df_clean['statut_libelle'] == 'Radiée']):,}

3. RÉPARTITION GÉOGRAPHIQUE :
   • Couvre les 20 arrondissements de Paris
   • Arrondissement avec le plus d'associations : {df_clean['arrondissement'].value_counts().index[0]}e

4. TYPOLOGIE :
   • Associations simples : {len(df_clean[df_clean['type_groupement'] == 'S']):,}
   • Unions : {len(df_clean[df_clean['type_groupement'] == 'U']):,}
   • Fédérations : {len(df_clean[df_clean['type_groupement'] == 'F']):,}

5. PÉRIODES DE CRÉATION :
   • Avant 1900 : {len(df_clean[df_clean['annee_creation'] < 1900]):,}
   • 20e siècle : {len(df_clean[df_clean['annee_creation'].between(1900, 1999)]):,}
   • 21e siècle : {len(df_clean[df_clean['annee_creation'] >= 2000]):,}

PERSPECTIVES D'ANALYSE :
• Analyser l'évolution des thématiques associatives par période
• Étudier la corrélation entre arrondissement et type d'association
• Analyser la longévité des associations selon leur objet
• Comparer avec d'autres départements français

 FICHIERS GÉNÉRÉS :
1. 'analyse_associations_paris.png' - Visualisations
2. 'periode_historique_associations.png' - Graphique historique
3. 'rapport_analyse_associations_paris.txt' - Rapport complet
4. 'associations_paris_nettoyees.csv' - Données nettoyées
""")

print("\n" + "=" * 70)
print("ANALYSE TERMINÉE AVEC SUCCÈS ! ")
print("=" * 70)