# ============================================================================
# APPLICATION WEB INTERACTIVE - ANALYSE DES DONNÉES RNA - ASSOCIATIONS DE PARIS
# MÊME LOGIQUE QUE VOTRE CODE, MAIS AVEC INTERFACE WEB STREAMLIT
# ============================================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
import base64
from io import BytesIO

warnings.filterwarnings('ignore')

# Configuration de la page
st.set_page_config(
    page_title="Analyse RNA - Associations de Paris",
    page_icon="🏛️",
    layout="wide"
)

# ============================================================================
# STYLE CSS PERSONNALISÉ
# ============================================================================

st.markdown("""
<style>
    /* Style principal */
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #1a2a6c, #b21f1f, #fdbb2d);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }

    .sub-title {
        font-size: 1.5rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 300;
    }

    /* Cartes de statistiques */
    .stat-card {
        background: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        margin: 10px;
        border-left: 5px solid #3498db;
        transition: transform 0.3s;
    }

    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }

    .stat-number {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2c3e50;
    }

    .stat-label {
        font-size: 1rem;
        color: #7f8c8d;
        margin-top: 5px;
    }

    /* Boutons stylisés */
    .stButton > button {
        background: linear-gradient(45deg, #3498db, #2980b9);
        color: white;
        border: none;
        padding: 10px 25px;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s;
        width: 100%;
    }

    .stButton > button:hover {
        background: linear-gradient(45deg, #2980b9, #1c5a7a);
        transform: scale(1.05);
    }

    /* Onglets */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #ecf0f1;
        border-radius: 10px 10px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #3498db;
        color: white;
    }

    /* Sidebar */
    .css-1d391kg {
        background-color: #2c3e50;
    }

    /* Graphiques */
    .plot-container {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        margin: 10px 0;
    }

    /* Tableaux */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    /* Section headers */
    .section-header {
        background: linear-gradient(90deg, #3498db, #2980b9);
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin: 20px 0;
        font-size: 1.3rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# FONCTIONS UTILITAIRES (VOTRE LOGIQUE ORIGINALE)
# ============================================================================

@st.cache_data
def charger_et_preparer_donnees():
    """Votre fonction de chargement des données"""
    # Chargement du fichier CSV
    df = pd.read_csv('rna_import_20250901_dpt_75.csv', sep=';', encoding='utf-8')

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

    # Extraire l'arrondissement du code postal
    df_clean['arrondissement'] = df_clean['code_postal'].str.extract(r'(\d{3})$')
    df_clean['arrondissement'] = df_clean['arrondissement'].str.replace('750', '').str.strip()

    # Calcul par décennie
    df_clean['decennie_creation'] = (df_clean['annee_creation'] // 10) * 10

    return df_clean


def analyser_periode_historique(df):
    """Votre fonction d'analyse par période historique"""
    df['periode_historique'] = pd.cut(
        df['annee_creation'],
        bins=[-np.inf, 1899, 1918, 1939, 1945, 1968, 1989, np.inf],
        labels=['Avant 1900', '1900-1918', '1919-1939', '1940-1945',
                '1946-1968', '1969-1989', '1990+']
    )
    return df['periode_historique'].value_counts().sort_index()


def generer_rapport_complet(df):
    """Votre fonction de génération de rapport"""
    rapport = []
    rapport.append("=" * 70)
    rapport.append("RAPPORT COMPLET D'ANALYSE DES ASSOCIATIONS RNA DE PARIS")
    rapport.append("=" * 70)

    # Données générales
    rapport.append(f"\n1. DONNÉES GÉNÉRALES")
    rapport.append(f"   • Nombre total d'associations : {len(df)}")
    rapport.append(f"   • Période couverte : {df['annee_creation'].min()} - {df['annee_creation'].max()}")
    rapport.append(f"   • Associations actives : {len(df[df['statut_libelle'] == 'Active'])}")
    rapport.append(f"   • Associations dissoutes : {len(df[df['statut_libelle'] == 'Dissoute'])}")

    # Répartition géographique
    rapport.append(f"\n2. RÉPARTITION GÉOGRAPHIQUE")
    top_5_arrondissements = df['arrondissement'].value_counts().head(5)
    for i, (arrond, count) in enumerate(top_5_arrondissements.items(), 1):
        rapport.append(f"   {i}. {arrond}e arrondissement : {count} associations")

    # Évolution temporelle
    rapport.append(f"\n3. ÉVOLUTION TEMPORELLE")
    creation_par_siecle = df['annee_creation'] // 100
    for siecle, count in creation_par_siecle.value_counts().sort_index().items():
        if siecle >= 18:
            rapport.append(f"   • {siecle}00s : {count} associations")

    rapport.append("\n" + "=" * 70)
    rapport.append("FIN DU RAPPORT")
    rapport.append("=" * 70)

    return "\n".join(rapport)


# ============================================================================
# FONCTIONS D'AFFICHAGE WEB
# ============================================================================

def afficher_metrics(df):
    """Afficher les métriques principales"""
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(df):,}</div>
            <div class="stat-label">Associations Total</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        actives = len(df[df['statut_libelle'] == 'Active'])
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{actives:,}</div>
            <div class="stat-label">Associations Actives</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        arr_max = df['arrondissement'].value_counts().index[0]
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{arr_max}e</div>
            <div class="stat-label">Arrondissement Leader</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        annee_ancienne = int(df['annee_creation'].min())
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{annee_ancienne}</div>
            <div class="stat-label">Plus Ancienne</div>
        </div>
        """, unsafe_allow_html=True)


def afficher_graphiques(df):
    """Afficher les graphiques"""
    st.markdown('<div class="section-header">📊 Visualisations des Données</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Distribution des Statuts")
        statut_counts = df['statut_libelle'].value_counts()
        fig1, ax1 = plt.subplots(figsize=(8, 6))
        statut_counts.plot(kind='bar', ax=ax1, color=['green', 'red', 'orange'])
        ax1.set_title('Distribution des statuts des associations')
        ax1.set_ylabel('Nombre d\'associations')
        ax1.tick_params(axis='x', rotation=0)
        plt.tight_layout()
        st.pyplot(fig1)

    with col2:
        st.markdown("#### Top 10 des Arrondissements")
        arrondissement_counts = df['arrondissement'].value_counts().head(10)
        fig2, ax2 = plt.subplots(figsize=(8, 6))
        arrondissement_counts.plot(kind='bar', ax=ax2, color='skyblue')
        ax2.set_title('Top 10 des arrondissements')
        ax2.set_ylabel('Nombre d\'associations')
        plt.tight_layout()
        st.pyplot(fig2)

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("#### Évolution par Décennie")
        decennie_counts = df[df['decennie_creation'] >= 1900]['decennie_creation'].value_counts().sort_index()
        fig3, ax3 = plt.subplots(figsize=(8, 6))
        decennie_counts.plot(kind='line', marker='o', ax=ax3, linewidth=2)
        ax3.set_title('Créations d\'associations par décennie')
        ax3.set_xlabel('Décennie')
        ax3.set_ylabel('Nombre de créations')
        ax3.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig3)

    with col4:
        st.markdown("#### Répartition des Types")
        groupement_counts = df['type_groupement_libelle'].value_counts()
        fig4, ax4 = plt.subplots(figsize=(8, 6))
        groupement_counts.plot(kind='pie', ax=ax4, autopct='%1.1f%%', startangle=90)
        ax4.set_title('Types de groupements')
        ax4.set_ylabel('')
        plt.tight_layout()
        st.pyplot(fig4)


# ============================================================================
# APPLICATION INTERACTIVE WEB
# ============================================================================

class ApplicationRNAWeb:
    """Version web de votre application interactive"""

    def __init__(self, df):
        self.df = df
        self.initialize_session_state()

    def initialize_session_state(self):
        if 'recherche_resultats' not in st.session_state:
            st.session_state.recherche_resultats = None
        if 'filtre_arrondissement' not in st.session_state:
            st.session_state.filtre_arrondissement = None

    def run(self):
        # Sidebar avec menu
        with st.sidebar:
            st.markdown("""
            <div style='text-align: center;'>
                <h2 style='color: #3498db;'>🏛️ Menu</h2>
                <hr>
            </div>
            """, unsafe_allow_html=True)

            option = st.radio(
                "Choisissez une action :",
                ["📊 Tableau de Bord", "🔍 Rechercher par Nom", "🏙️ Filtrer par Arrondissement",
                 "🎯 Analyser par Thématique", "📈 Statistiques Avancées", "💾 Exporter Données"]
            )

            st.markdown("---")
            st.markdown("### Filtres")

            # Filtres dynamiques
            statut_filter = st.multiselect(
                "Statut des associations",
                options=self.df['statut_libelle'].unique(),
                default=['Active']
            )

            annee_min = int(self.df['annee_creation'].min())
            annee_max = int(self.df['annee_creation'].max())
            annee_range = st.slider(
                "Période de création",
                min_value=annee_min,
                max_value=annee_max,
                value=(1900, annee_max)
            )

            # Appliquer les filtres
            df_filtre = self.df.copy()
            if statut_filter:
                df_filtre = df_filtre[df_filtre['statut_libelle'].isin(statut_filter)]
            df_filtre = df_filtre[
                (df_filtre['annee_creation'] >= annee_range[0]) &
                (df_filtre['annee_creation'] <= annee_range[1])
                ]

        # Contenu principal selon l'option choisie
        if option == "📊 Tableau de Bord":
            self.afficher_tableau_de_bord(df_filtre)

        elif option == "🔍 Rechercher par Nom":
            self.rechercher_par_nom(df_filtre)

        elif option == "🏙️ Filtrer par Arrondissement":
            self.filtrer_arrondissement(df_filtre)

        elif option == "🎯 Analyser par Thématique":
            self.analyser_thematique(df_filtre)

        elif option == "📈 Statistiques Avancées":
            self.afficher_statistiques_avancees(df_filtre)

        elif option == "💾 Exporter Données":
            self.exporter_donnees(df_filtre)

    def afficher_tableau_de_bord(self, df):
        """Tableau de bord principal"""
        st.markdown('<h1 class="main-title">🏛️ Analyse des Associations Parisiennes</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-title">Répertoire National des Associations - Ville de Paris</p>',
                    unsafe_allow_html=True)

        # Métriques
        afficher_metrics(df)

        # Graphiques
        afficher_graphiques(df)

        # Période historique
        st.markdown('<div class="section-header">📅 Répartition par Période Historique</div>', unsafe_allow_html=True)
        periode_counts = analyser_periode_historique(df)

        fig_periode, ax_periode = plt.subplots(figsize=(10, 6))
        periode_counts.plot(kind='bar', ax=ax_periode, color='steelblue')
        ax_periode.set_title('Répartition des associations par période historique')
        ax_periode.set_xlabel('Période historique')
        ax_periode.set_ylabel('Nombre d\'associations')
        ax_periode.tick_params(axis='x', rotation=45)
        plt.tight_layout()
        st.pyplot(fig_periode)

    def rechercher_par_nom(self, df):
        """Recherche par nom"""
        st.markdown('<div class="section-header">🔍 Recherche d\'Associations</div>', unsafe_allow_html=True)

        col1, col2 = st.columns([3, 1])
        with col1:
            terme = st.text_input("Entrez un nom ou mot-clé :", placeholder="Ex: sport, culture, musique...")

        with col2:
            nombre_resultats = st.selectbox("Résultats", [10, 25, 50, 100])

        if terme:
            resultats = df[df['nom_association'].str.contains(terme, case=False, na=False)]
            st.success(f"**{len(resultats)}** association(s) trouvée(s)")

            if not resultats.empty:
                st.dataframe(
                    resultats[['nom_association', 'annee_creation', 'arrondissement', 'statut_libelle', 'objet']].head(
                        nombre_resultats),
                    use_container_width=True,
                    height=400
                )
            else:
                st.warning("Aucune association trouvée avec ce terme.")

    def filtrer_arrondissement(self, df):
        """Filtrer par arrondissement"""
        st.markdown('<div class="section-header">🏙️ Associations par Arrondissement</div>', unsafe_allow_html=True)

        # Sélection de l'arrondissement
        arrondissements = sorted(df['arrondissement'].dropna().unique())
        arrondissement_choisi = st.selectbox(
            "Sélectionnez un arrondissement :",
            options=arrondissements
        )

        if arrondissement_choisi:
            resultats = df[df['arrondissement'] == arrondissement_choisi]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total", len(resultats))
            with col2:
                st.metric("Actives", len(resultats[resultats['statut_libelle'] == 'Active']))
            with col3:
                st.metric("Année moyenne", int(resultats['annee_creation'].mean()))

            if not resultats.empty:
                st.dataframe(
                    resultats[['nom_association', 'annee_creation', 'statut_libelle', 'objet']].head(20),
                    use_container_width=True
                )

    def analyser_thematique(self, df):
        """Analyse par thématique"""
        st.markdown('<div class="section-header">🎯 Analyse Thématique</div>', unsafe_allow_html=True)

        # Liste des mots-clés (votre logique originale)
        keywords = [
            'sport', 'culture', 'éducation', 'social', 'religieux',
            'musique', 'théâtre', 'art', 'jeunesse', 'famille',
            'catholique', 'professionnel', 'études', 'patronage',
            'amicale', 'anciens combattants', 'solidarité', 'charité'
        ]

        # Analyser les occurrences
        all_objets = ' '.join(df['objet'].dropna().astype(str)).lower()
        resultats = {}

        for keyword in keywords:
            count = all_objets.count(keyword.lower())
            if count > 0:
                resultats[keyword] = count

        # Afficher les résultats
        if resultats:
            st.markdown("### 📊 Fréquence des Thématiques")
            for keyword, count in sorted(resultats.items(), key=lambda x: x[1], reverse=True):
                progress = count / max(resultats.values())
                st.write(f"**{keyword.title()}** : {count} occurrences")
                st.progress(progress)

        # Recherche par thématique spécifique
        st.markdown("### 🔍 Recherche par Thématique")
        thematique_choisie = st.selectbox(
            "Choisissez une thématique :",
            options=sorted(resultats.keys())
        )

        if thematique_choisie:
            assos_thematique = df[df['objet'].str.contains(thematique_choisie, case=False, na=False)]
            st.write(f"**{len(assos_thematique)}** associations dans la thématique '{thematique_choisie}'")

            if not assos_thematique.empty:
                st.dataframe(
                    assos_thematique[['nom_association', 'annee_creation', 'arrondissement']].head(15),
                    use_container_width=True
                )

    def afficher_statistiques_avancees(self, df):
        """Afficher les statistiques avancées"""
        st.markdown('<div class="section-header">📈 Statistiques Avancées</div>', unsafe_allow_html=True)

        # Générer le rapport complet
        rapport = generer_rapport_complet(df)

        # Afficher dans un expander
        with st.expander("📋 Voir le Rapport Complet"):
            st.text_area("Rapport détaillé :", rapport, height=400)

        # Statistiques additionnelles
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### 📅 Créations Récentes")
            recentes = df[df['annee_creation'] >= 2020]
            st.metric("Depuis 2020", len(recentes))

        with col2:
            st.markdown("### 🏢 Types d'Associations")
            simples = len(df[df['type_groupement'] == 'S'])
            st.metric("Associations Simples", f"{simples:,}")

        with col3:
            st.markdown("### 📍 Distribution")
            arrond_unique = df['arrondissement'].nunique()
            st.metric("Arrondissements couverts", arrond_unique)

        # Top 5 des arrondissements
        st.markdown("### 🥇 Top 5 des Arrondissements")
        top_arrond = df['arrondissement'].value_counts().head(5)

        fig_top, ax_top = plt.subplots(figsize=(10, 4))
        top_arrond.plot(kind='barh', ax=ax_top, color='lightcoral')
        ax_top.set_xlabel('Nombre d\'associations')
        plt.tight_layout()
        st.pyplot(fig_top)

    def exporter_donnees(self, df):
        """Exporter les données"""
        st.markdown('<div class="section-header">💾 Export des Données</div>', unsafe_allow_html=True)

        st.write("### Options d'export :")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📥 Exporter toutes les données"):
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Télécharger CSV complet",
                    data=csv,
                    file_name="associations_paris_complet.csv",
                    mime="text/csv"
                )

        with col2:
            if st.button("✅ Exporter associations actives"):
                actives = df[df['statut_libelle'] == 'Active']
                csv = actives.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Télécharger CSV actives",
                    data=csv,
                    file_name="associations_paris_actives.csv",
                    mime="text/csv"
                )

        with col3:
            if st.button("📊 Exporter statistiques"):
                stats = pd.DataFrame({
                    'Métrique': ['Total', 'Actives', 'Dissoutes', 'Arrondissements', 'Année min', 'Année max'],
                    'Valeur': [
                        len(df),
                        len(df[df['statut_libelle'] == 'Active']),
                        len(df[df['statut_libelle'] == 'Dissoute']),
                        df['arrondissement'].nunique(),
                        int(df['annee_creation'].min()),
                        int(df['annee_creation'].max())
                    ]
                })
                csv = stats.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Télécharger statistiques",
                    data=csv,
                    file_name="statistiques_associations.csv",
                    mime="text/csv"
                )

        # Prévisualisation des données
        st.markdown("### 👁️ Prévisualisation des données")
        st.dataframe(df.head(100), use_container_width=True, height=400)


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def main():
    # En-tête
    st.markdown('<h1 class="main-title">🏛️ RNA - Associations de Paris</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Application Interactive d\'Analyse des Données Associatives</p>',
                unsafe_allow_html=True)

    # Barre de progression pour le chargement
    with st.spinner('🔄 Chargement des données en cours...'):
        df = charger_et_preparer_donnees()

    if df is not None:
        # Initialiser et lancer l'application
        app = ApplicationRNAWeb(df)
        app.run()

        # Footer
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #7f8c8d; font-size: 0.9rem;'>
            <p>📊 Application développée avec Streamlit | Données RNA - Ministère de l'Intérieur</p>
            <p>🔗 Basée sur le code d'analyse originale</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.error("❌ Erreur lors du chargement des données. Vérifiez le fichier CSV.")


# ============================================================================
# LANCEMENT
# ============================================================================

if __name__ == "__main__":
    main()