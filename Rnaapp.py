# ============================================================================
# APPLICATION WEB - ANALYSE DES ASSOCIATIONS POUR PERSONNES HANDICAPÉES À PARIS
# ============================================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import folium
from streamlit_folium import folium_static

warnings.filterwarnings('ignore')

# Configuration de la page
st.set_page_config(
    page_title="Associations Handicap - Paris",
    page_icon="♿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# STYLE CSS PERSONNALISÉ POUR LE HANDICAP
# ============================================================================

st.markdown("""
<style>
    /* Style principal */
    .main-title {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #0066CC, #00CC99, #FF9900);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        padding: 10px;
    }

    .sub-title {
        font-size: 1.3rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 300;
    }

    /* Cartes de statistiques */
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 20px;
        color: white;
        margin: 10px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        transition: transform 0.3s;
    }

    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
    }

    .stat-number {
        font-size: 2.8rem;
        font-weight: bold;
        text-align: center;
    }

    .stat-label {
        font-size: 1.1rem;
        text-align: center;
        opacity: 0.9;
    }

    /* Section spéciale handicap */
    .handicap-section {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 25px;
        border-radius: 15px;
        border-left: 8px solid #0066CC;
        margin: 20px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }

    /* Boutons stylisés */
    .stButton > button {
        background: linear-gradient(45deg, #0066CC, #00CC99);
        color: white;
        border: none;
        padding: 12px 30px;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s;
        width: 100%;
    }

    .stButton > button:hover {
        background: linear-gradient(45deg, #0052a3, #00b386);
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0, 102, 204, 0.4);
    }

    /* Onglets */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #e3f2fd;
        border-radius: 10px 10px 0 0;
        padding: 15px 25px;
        font-weight: 600;
        color: #0066CC;
    }

    .stTabs [aria-selected="true"] {
        background-color: #0066CC;
        color: white;
    }

    /* Badges */
    .badge {
        display: inline-block;
        padding: 5px 15px;
        background: linear-gradient(45deg, #00CC99, #0066CC);
        color: white;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 2px;
    }

    /* Tooltip personnalisé */
    .tooltip {
        position: relative;
        display: inline-block;
        border-bottom: 1px dotted #0066CC;
    }

    .tooltip .tooltiptext {
        visibility: hidden;
        background-color: #0066CC;
        color: white;
        text-align: center;
        padding: 5px;
        border-radius: 6px;
        position: absolute;
        z-index: 1;
    }

    .tooltip:hover .tooltiptext {
        visibility: visible;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# FONCTIONS DE CHARGEMENT ET FILTRAGE HANDICAP
# ============================================================================

@st.cache_data
def charger_et_filtrer_handicap():
    """Charger et filtrer spécifiquement les associations handicap"""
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
    statut_mapping = {'A': 'Active', 'D': 'Dissoute', 'R': 'Radiée'}
    df_clean['statut_libelle'] = df_clean['statut'].map(statut_mapping)

    # Standardiser le type de groupement
    groupement_mapping = {'S': 'Simple', 'U': 'Union', 'F': 'Fédération'}
    df_clean['type_groupement_libelle'] = df_clean['type_groupement'].map(groupement_mapping)

    # Extraire l'arrondissement
    df_clean['arrondissement'] = df_clean['code_postal'].str.extract(r'(\d{3})$')
    df_clean['arrondissement'] = df_clean['arrondissement'].str.replace('750', '').str.strip()

    # Calcul par décennie
    df_clean['decennie_creation'] = (df_clean['annee_creation'] // 10) * 10

    # ========================================================================
    # FILTRAGE SPÉCIFIQUE POUR LE HANDICAP
    # ========================================================================

    # Mots-clés spécifiques au handicap (liste exhaustive)
    mots_cles_handicap = [
        # Handicap général
        'handicap', 'handicapé', 'handicapée', 'handicapés', 'handicapées',
        'handicapant', 'handicapante', 'handicapants', 'handicapantes',

        # Types de handicaps
        'autisme', 'autiste', 'autistes', 'TSA', 'trouble spectre autistique',
        'trisomie', 'trisomique', 'down',
        'surdité', 'sourd', 'sourde', 'sourds', 'sourdes', 'malentendant',
        'cécité', 'aveugle', 'non-voyant', 'déficient visuel',
        'paraplégique', 'tétraplégique', 'hémiplégique',
        'déficient moteur', 'moteur', 'physique',
        'mental', 'psychique', 'psychique', 'cognitif',
        'dyslexie', 'dyspraxie', 'dysphasie', 'dys',

        # Termes associés
        'fauteuil', 'roulant', 'accessibilité', 'inclusion',
        'adapté', 'adaptée', 'adaptation', 'insertion',
        'dépendance', 'dépendant', 'dépendante',
        'invalidité', 'invalide', 'infirmité',
        'incapacité', 'incapable', 'déficience',
        'rééducation', 'réadaptation',

        # Structures et aides
        'APF', 'UNAPEI', 'APAJH', 'ADAPEI',
        'MAS', 'FAM', 'ESAT', 'IME', 'IMPro',
        'SAMSAH', 'SESSAD', 'SAVS', 'PH',
        'AAH', 'PCH', 'AEEH', 'RQTH',

        # Sports adaptés
        'handisport', 'sport adapté', 'paralympique',

        # Éducation spécialisée
        'ULIS', 'CLIS', 'SEGPA', 'enseignement adapté',

        # Termes médicaux
        'polyhandicap', 'plurihandicap', 'multihandicap',
        'IMC', 'infirmité motrice cérébrale',
        'Alzheimer', 'Alzeihmer', 'parkinson', 'sclérose',

        # Associations connues
        'APF France handicap', 'Unapei', 'Handicap International'
    ]

    # Créer un motif regex pour la recherche
    pattern = '|'.join(mots_cles_handicap)

    # Filtrer les associations concernant le handicap
    mask = df_clean['objet'].str.contains(pattern, case=False, na=False) | \
           df_clean['nom_association'].str.contains(pattern, case=False, na=False)

    df_handicap = df_clean[mask].copy()

    # Ajouter une colonne pour le type de handicap détecté
    def detecter_type_handicap(objet):
        types = []
        objet_lower = str(objet).lower()

        if any(mot in objet_lower for mot in ['autisme', 'autiste', 'tsa']):
            types.append('Autisme')
        if any(mot in objet_lower for mot in ['sourd', 'surdité', 'malentendant']):
            types.append('Auditif')
        if any(mot in objet_lower for mot in ['aveugle', 'cécité', 'visuel', 'voyant']):
            types.append('Visuel')
        if any(mot in objet_lower for mot in ['moteur', 'physique', 'fauteuil', 'paraplég']):
            types.append('Moteur')
        if any(mot in objet_lower for mot in ['mental', 'psychique', 'cognitif']):
            types.append('Mental/Psychique')
        if any(mot in objet_lower for mot in ['polyhandicap', 'plurihandicap', 'multihandicap']):
            types.append('Polyhandicap')
        if any(mot in objet_lower for mot in ['dyslexie', 'dyspraxie', 'dysphasie']):
            types.append('Troubles DYS')

        return ', '.join(types) if types else 'Handicap général'

    df_handicap['type_handicap'] = df_handicap['objet'].apply(detecter_type_handicap)

    # Catégoriser par domaine d'action
    def categoriser_domaine(objet):
        objet_lower = str(objet).lower()

        if any(mot in objet_lower for mot in ['sport', 'handisport', 'loisir']):
            return 'Sports & Loisirs'
        elif any(mot in objet_lower for mot in ['éducation', 'scolaire', 'école', 'enseignement']):
            return 'Éducation'
        elif any(mot in objet_lower for mot in ['travail', 'emploi', 'professionnel', 'insertion']):
            return 'Emploi & Insertion'
        elif any(mot in objet_lower for mot in ['médical', 'soin', 'thérapie', 'rééducation']):
            return 'Médical & Soins'
        elif any(mot in objet_lower for mot in ['aide à domicile', 'accompagnement', 'domicile']):
            return 'Aide à domicile'
        elif any(mot in objet_lower for mot in ['défense', 'droit', 'juridique']):
            return 'Défense des droits'
        else:
            return 'Autres actions'

    df_handicap['domaine_action'] = df_handicap['objet'].apply(categoriser_domaine)

    return df_clean, df_handicap


# ============================================================================
# FONCTIONS DE VISUALISATION SPÉCIFIQUES HANDICAP
# ============================================================================

def afficher_metrics_handicap(df_handicap):
    """Afficher les métriques spécifiques au handicap"""
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(df_handicap):,}</div>
            <div class="stat-label">Associations Handicap</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        actives = len(df_handicap[df_handicap['statut_libelle'] == 'Active'])
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #00CC99 0%, #009966 100%);">
            <div class="stat-number">{actives:,}</div>
            <div class="stat-label">Associations Actives</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        types_handicap = df_handicap['type_handicap'].nunique()
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #FF9900 0%, #CC6600 100%);">
            <div class="stat-number">{types_handicap}</div>
            <div class="stat-label">Types de Handicap</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        arr_max = df_handicap['arrondissement'].value_counts().index[0]
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #9966CC 0%, #663399 100%);">
            <div class="stat-number">{arr_max}e</div>
            <div class="stat-label">Arrondissement Leader</div>
        </div>
        """, unsafe_allow_html=True)


def creer_graphique_types_handicap(df_handicap):
    """Créer un graphique des types de handicap"""
    type_counts = df_handicap['type_handicap'].value_counts()

    fig = px.bar(
        x=type_counts.index,
        y=type_counts.values,
        labels={'x': 'Type de handicap', 'y': "Nombre d'associations"},
        color=type_counts.values,
        color_continuous_scale='Viridis',
        title='Répartition par type de handicap'
    )

    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )

    return fig


def creer_graphique_domaines(df_handicap):
    """Créer un graphique des domaines d'action"""
    domaine_counts = df_handicap['domaine_action'].value_counts()

    fig = px.pie(
        values=domaine_counts.values,
        names=domaine_counts.index,
        title='Répartition par domaine d\'action',
        color_discrete_sequence=px.colors.qualitative.Set3,
        hole=0.4
    )

    fig.update_layout(height=400)
    return fig


def creer_carte_arrondissements(df_handicap):
    """Créer une carte des arrondissements parisiens"""
    # Coordonnées approximatives des arrondissements
    arrondissement_coords = {
        '01': (48.8630, 2.3445), '02': (48.8674, 2.3423), '03': (48.8633, 2.3600),
        '04': (48.8558, 2.3568), '05': (48.8447, 2.3474), '06': (48.8510, 2.3311),
        '07': (48.8566, 2.3174), '08': (48.8728, 2.3163), '09': (48.8749, 2.3394),
        '10': (48.8764, 2.3584), '11': (48.8575, 2.3797), '12': (48.8415, 2.3889),
        '13': (48.8320, 2.3556), '14': (48.8331, 2.3262), '15': (48.8412, 2.2996),
        '16': (48.8638, 2.2769), '17': (48.8837, 2.3061), '18': (48.8927, 2.3444),
        '19': (48.8817, 2.3822), '20': (48.8648, 2.3984)
    }

    # Compter les associations par arrondissement
    arrond_counts = df_handicap['arrondissement'].value_counts()

    # Créer la carte Folium
    m = folium.Map(location=[48.8566, 2.3522], zoom_start=12, tiles='CartoDB positron')

    # Ajouter des marqueurs pour chaque arrondissement
    for arrond, count in arrond_counts.items():
        if arrond in arrondissement_coords:
            lat, lon = arrondissement_coords[arrond]

            # Taille du marqueur proportionnelle au nombre d'associations
            radius = min(20 + count * 2, 60)

            # Couleur en fonction du nombre d'associations
            if count > 10:
                color = '#0066CC'
            elif count > 5:
                color = '#00CC99'
            else:
                color = '#FF9900'

            folium.CircleMarker(
                location=[lat, lon],
                radius=radius,
                popup=f"<b>{arrond}e arrondissement</b><br>{count} associations handicap",
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.6
            ).add_to(m)

    return m


def generer_rapport_handicap(df_handicap):
    """Générer un rapport spécifique handicap"""
    rapport = []


    rapport.append("RAPPORT D'ANALYSE - ASSOCIATIONS HANDICAP DE PARIS")


    # Statistiques générales
    rapport.append(f"\n STATISTIQUES GÉNÉRALES")
    rapport.append(f"   • Nombre total d'associations handicap : {len(df_handicap)}")
    rapport.append(f"   • Associations actives : {len(df_handicap[df_handicap['statut_libelle'] == 'Active'])}")
    rapport.append(
        f"   • Période de création : {int(df_handicap['annee_creation'].min())} - {int(df_handicap['annee_creation'].max())}")

    # Types de handicap
    rapport.append(f"\n TYPES DE HANDICAP REPRÉSENTÉS")
    type_counts = df_handicap['type_handicap'].value_counts()
    for type_h, count in type_counts.head(10).items():
        rapport.append(f"   • {type_h} : {count} associations")

    # Domaines d'action
    rapport.append(f"\n DOMAINES D'ACTION PRINCIPAUX")
    domaine_counts = df_handicap['domaine_action'].value_counts()
    for domaine, count in domaine_counts.items():
        pourcentage = (count / len(df_handicap)) * 100
        rapport.append(f"   • {domaine} : {count} associations ({pourcentage:.1f}%)")

    # Arrondissements
    rapport.append(f"\n RÉPARTITION GÉOGRAPHIQUE")
    top_arrond = df_handicap['arrondissement'].value_counts().head(5)
    for i, (arrond, count) in enumerate(top_arrond.items(), 1):
        rapport.append(f"   {i}. {arrond}e arrondissement : {count} associations")

    # Évolution temporelle
    rapport.append(f"\n ÉVOLUTION TEMPORELLE")
    recentes = len(df_handicap[df_handicap['annee_creation'] >= 2000])
    anciennes = len(df_handicap[df_handicap['annee_creation'] < 2000])
    rapport.append(f"   • Créées avant 2000 : {anciennes} associations")
    rapport.append(f"   • Créées depuis 2000 : {recentes} associations")

    # Associations notables
    rapport.append(f"\n ASSOCIATIONS NOTABLES")

    # Plus ancienne
    plus_ancienne = df_handicap.nsmallest(1, 'annee_creation')
    if not plus_ancienne.empty:
        nom = plus_ancienne.iloc[0]['nom_association'][:50]
        annee = int(plus_ancienne.iloc[0]['annee_creation'])
        rapport.append(f"   • Plus ancienne : {nom}... ({annee})")

    # Plus récentes
    plus_recentes = df_handicap.nlargest(3, 'annee_creation')
    for idx, row in plus_recentes.iterrows():
        rapport.append(f"   • Récente : {row['nom_association'][:40]}... ({int(row['annee_creation'])})")

    rapport.append("\n" + "=" * 80)
    rapport.append("RECOMMANDATIONS POUR L'ACTION")
    rapport.append("=" * 80)

    # Recommandations basées sur l'analyse
    if len(df_handicap) < 100:
        rapport.append("\n  Attention : Nombre limité d'associations identifiées")
        rapport.append("   • Élargir la recherche avec plus de mots-clés")
        rapport.append("   • Vérifier les associations généralistes qui incluent le handicap")

    arrond_avec_peu = df_handicap['arrondissement'].value_counts().nsmallest(3)
    if len(arrond_avec_peu) > 0:
        rapport.append(f"\n Zones à renforcer :")
        for arrond, count in arrond_avec_peu.items():
            rapport.append(f"   • {arrond}e arrondissement : seulement {count} association(s)")

    rapport.append("\n" + "=" * 80)

    return "\n".join(rapport)


# ============================================================================
# APPLICATION PRINCIPALE
# ============================================================================

def main():
    # En-tête avec focus handicap
    st.markdown('<h1 class="main-title"> Associations Handicap - Paris</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-title">Analyse approfondie des associations dédiées aux personnes handicapées dans Paris</p>',
        unsafe_allow_html=True)

    # Chargement des données avec barre de progression
    with st.spinner(' Recherche des associations handicap...'):
        df_all, df_handicap = charger_et_filtrer_handicap()

    # Sidebar avec filtres
    with st.sidebar:
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #0066CC;'> Filtres Handicap</h2>
            <hr>
        </div>
        """, unsafe_allow_html=True)

        # Filtres dynamiques
        st.markdown(" Filtres d'analyse")

        statut_filter = st.multiselect(
            "Statut des associations",
            options=df_handicap['statut_libelle'].unique(),
            default=['Active']
        )

        type_handicap_filter = st.multiselect(
            "Type de handicap",
            options=sorted(df_handicap['type_handicap'].unique()),
            default=[]
        )

        domaine_filter = st.multiselect(
            "Domaine d'action",
            options=sorted(df_handicap['domaine_action'].unique()),
            default=[]
        )

        arrondissement_filter = st.multiselect(
            "Arrondissement",
            options=sorted(df_handicap['arrondissement'].dropna().unique()),
            default=[]
        )

        # Appliquer les filtres
        df_filtre = df_handicap.copy()

        if statut_filter:
            df_filtre = df_filtre[df_filtre['statut_libelle'].isin(statut_filter)]

        if type_handicap_filter:
            df_filtre = df_filtre[df_filtre['type_handicap'].isin(type_handicap_filter)]

        if domaine_filter:
            df_filtre = df_filtre[df_filtre['domaine_action'].isin(domaine_filter)]

        if arrondissement_filter:
            df_filtre = df_filtre[df_filtre['arrondissement'].isin(arrondissement_filter)]

        st.markdown("---")

        # Export des données
        st.markdown(" Export des données")
        if st.button("📥 Exporter les données filtrées"):
            csv = df_filtre.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Télécharger CSV",
                data=csv,
                file_name="associations_handicap_paris.csv",
                mime="text/csv"
            )

        # Statistiques rapides
        st.markdown("---")
        st.markdown(" Aperçu")
        st.metric("Associations filtrées", len(df_filtre))
        st.metric("Types de handicap", df_filtre['type_handicap'].nunique())

    # Onglets principaux
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        " Tableau de bord",
        "Carte",
        " Recherche",
        " Liste détaillée",
        " Rapport complet"
    ])

    with tab1:
        # Métriques principales
        afficher_metrics_handicap(df_filtre)

        # Section d'introduction
        st.markdown('<div class="handicap-section">', unsafe_allow_html=True)
        st.markdown(" Présentation de l'analyse")
        st.markdown("""
        Cette analyse se concentre spécifiquement sur les associations parisiennes dédiées aux personnes handicapées.
        Les données ont été filtrées à partir du Répertoire National des Associations (RNA) en utilisant une liste
        exhaustive de mots-clés relatifs aux différents types de handicaps.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

        # Graphiques principaux
        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(creer_graphique_types_handicap(df_filtre), use_container_width=True)

        with col2:
            st.plotly_chart(creer_graphique_domaines(df_filtre), use_container_width=True)

        # Évolution temporelle
        st.markdown(" Évolution des créations")
        if not df_filtre.empty:
            fig_temp, ax_temp = plt.subplots(figsize=(10, 4))
            annees_valides = df_filtre[df_filtre['annee_creation'].between(1900, 2025)]
            annees_valides['annee_creation'].value_counts().sort_index().plot(kind='area', ax=ax_temp, alpha=0.6,
                                                                              color='#0066CC')
            ax_temp.set_xlabel('Année de création')
            ax_temp.set_ylabel('Nombre d\'associations')
            ax_temp.grid(True, alpha=0.3)
            plt.tight_layout()
            st.pyplot(fig_temp)

    with tab2:
        st.markdown(" Carte des associations handicap par arrondissement")

        if not df_filtre.empty:
            # Carte interactive
            carte = creer_carte_arrondissements(df_filtre)
            folium_static(carte, width=900, height=500)

            # Légende
            col_leg1, col_leg2, col_leg3 = st.columns(3)
            with col_leg1:
                st.markdown(
                    '<div style="background-color: #0066CC; padding: 10px; border-radius: 5px; color: white; text-align: center;">🔵 Plus de 10 associations</div>',
                    unsafe_allow_html=True)
            with col_leg2:
                st.markdown(
                    '<div style="background-color: #00CC99; padding: 10px; border-radius: 5px; color: white; text-align: center;">🟢 5-10 associations</div>',
                    unsafe_allow_html=True)
            with col_leg3:
                st.markdown(
                    '<div style="background-color: #FF9900; padding: 10px; border-radius: 5px; color: white; text-align: center;">🟠 Moins de 5 associations</div>',
                    unsafe_allow_html=True)

            # Tableau des données
            st.markdown(" Données par arrondissement")
            arrond_data = df_filtre['arrondissement'].value_counts().reset_index()
            arrond_data.columns = ['Arrondissement', 'Nombre d\'associations']
            arrond_data = arrond_data.sort_values('Arrondissement')

            st.dataframe(arrond_data, use_container_width=True, height=300)
        else:
            st.warning("Aucune donnée à afficher sur la carte avec les filtres actuels.")

    with tab3:
        st.markdown(" Recherche avancée d'associations")

        col_search1, col_search2 = st.columns([3, 1])

        with col_search1:
            recherche = st.text_input(
                "Rechercher dans le nom ou l'objet :",
                placeholder="Ex: autisme, fauteuil, inclusion..."
            )

        with col_search2:
            nombre_resultats = st.selectbox("Résultats", [10, 25, 50, 100], index=0)

        if recherche:
            mask = (
                    df_filtre['nom_association'].str.contains(recherche, case=False, na=False) |
                    df_filtre['objet'].str.contains(recherche, case=False, na=False) |
                    df_filtre['type_handicap'].str.contains(recherche, case=False, na=False)
            )
            resultats = df_filtre[mask]

            if not resultats.empty:
                st.success(f"**{len(resultats)}** association(s) trouvée(s)")

                # Affichage des résultats
                for idx, row in resultats.head(nombre_resultats).iterrows():
                    with st.expander(f" {row['nom_association'][:80]}"):
                        col_info1, col_info2 = st.columns(2)

                        with col_info1:
                            st.markdown(f"** Arrondissement :** {row['arrondissement']}e")
                            st.markdown(
                                f"** Année de création :** {int(row['annee_creation']) if not pd.isna(row['annee_creation']) else 'Inconnue'}")
                            st.markdown(f"** Statut :** {row['statut_libelle']}")

                        with col_info2:
                            st.markdown(f"** Type de handicap :** {row['type_handicap']}")
                            st.markdown(f"** Domaine d'action :** {row['domaine_action']}")
                            st.markdown(f"** Code postal :** {row['code_postal']}")

                        st.markdown(f"** Objet de l'association :**")
                        st.info(row['objet'][:500] + "..." if len(str(row['objet'])) > 500 else row['objet'])
            else:
                st.warning("Aucune association trouvée avec ce terme de recherche.")

        # Recherche par type de handicap
        st.markdown(" Recherche par type spécifique")

        types_disponibles = df_filtre['type_handicap'].unique()
        col_types = st.columns(3)

        for idx, type_h in enumerate(sorted(types_disponibles)):
            with col_types[idx % 3]:
                count = len(df_filtre[df_filtre['type_handicap'] == type_h])
                if st.button(f"{type_h} ({count})", key=f"type_{idx}"):
                    st.session_state.selected_type = type_h

        if 'selected_type' in st.session_state:
            type_selected = st.session_state.selected_type
            assos_type = df_filtre[df_filtre['type_handicap'] == type_selected]

            st.markdown(f"### Associations pour : {type_selected}")
            st.dataframe(
                assos_type[['nom_association', 'annee_creation', 'arrondissement', 'domaine_action']],
                use_container_width=True,
                height=400
            )

    with tab4:
        st.markdown(" Liste complète des associations")

        if not df_filtre.empty:
            # Options d'affichage
            col_view1, col_view2, col_view3 = st.columns(3)

            with col_view1:
                tri = st.selectbox("Trier par", ['Nom', 'Année', 'Arrondissement', 'Type de handicap'])

            with col_view2:
                ordre = st.selectbox("Ordre", ['Croissant', 'Décroissant'])

            with col_view3:
                items_par_page = st.selectbox("Associations par page", [10, 25, 50, 100])

            # Application du tri
            if tri == 'Nom':
                df_affiche = df_filtre.sort_values('nom_association', ascending=(ordre == 'Croissant'))
            elif tri == 'Année':
                df_affiche = df_filtre.sort_values('annee_creation', ascending=(ordre == 'Croissant'))
            elif tri == 'Arrondissement':
                df_affiche = df_filtre.sort_values('arrondissement', ascending=(ordre == 'Croissant'))
            else:
                df_affiche = df_filtre.sort_values('type_handicap', ascending=(ordre == 'Croissant'))

            # Pagination simple
            total_pages = (len(df_affiche) // items_par_page) + 1
            page = st.number_input("Page", min_value=1, max_value=total_pages, value=1)

            start_idx = (page - 1) * items_par_page
            end_idx = start_idx + items_par_page

            st.dataframe(
                df_affiche.iloc[start_idx:end_idx][[
                    'nom_association', 'annee_creation', 'arrondissement',
                    'type_handicap', 'domaine_action', 'statut_libelle'
                ]],
                use_container_width=True,
                height=500
            )

            st.caption(f"Page {page} sur {total_pages} • {len(df_filtre)} associations au total")
        else:
            st.info("Aucune association à afficher avec les filtres actuels.")

    with tab5:
        st.markdown(" Rapport complet d'analyse")

        # Générer le rapport
        rapport = generer_rapport_handicap(df_filtre)

        # Afficher le rapport
        with st.expander(" Voir le rapport complet", expanded=True):
            st.text_area("Rapport détaillé :", rapport, height=500)

        # Télécharger le rapport
        st.download_button(
            label="📥 Télécharger le rapport (TXT)",
            data=rapport,
            file_name="rapport_associations_handicap_paris.txt",
            mime="text/plain"
        )

        # Statistiques détaillées
        st.markdown(" Statistiques détaillées")

        col_stat1, col_stat2, col_stat3 = st.columns(3)

        with col_stat1:
            age_moyen = 2024 - df_filtre['annee_creation'].mean()
            st.metric("Âge moyen des associations", f"{age_moyen:.1f} ans")

        with col_stat2:
            taux_actives = (len(df_filtre[df_filtre['statut_libelle'] == 'Active']) / len(df_filtre)) * 100
            st.metric("Taux d'associations actives", f"{taux_actives:.1f}%")

        with col_stat3:
            diversite_types = df_filtre['type_handicap'].nunique()
            st.metric("Diversité des handicaps", diversite_types)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #7f8c8d; font-size: 0.9rem; padding: 20px;'>
        <p> <strong>Application dédiée à l'analyse des associations handicap à Paris</strong></p>
        <p>Données RNA • Ministère de l'Intérieur • Analyse focalisée sur le handicap</p>
        <p> Mots-clés utilisés : handicap, autisme, surdité, cécité, moteur, mental, inclusion, accessibilité</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# LANCEMENT DE L'APPLICATION
# ============================================================================

if __name__ == "__main__":
    main()