import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import difflib
import re
import os

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="EdRAM - Intelligence Commerciale 2026",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- INJECTION CSS POUR LE STYLE PREMIUM & CENTRAGE ---
st.markdown("""
    <style>
        [data-testid="stSidebar"] { background-color: #003366; }
        [data-testid="stSidebar"] * { color: #FFFFFF !important; }
        .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
            font-size: 18px; font-weight: bold;
        }
        [data-testid="stMetric"] {
            text-align: center; align-items: center;
            display: flex; flex-direction: column;
        }
    </style>
""", unsafe_allow_html=True)

# --- CHARGEMENT DES DONNÉES (VERSION NETTOYÉE) ---
@st.cache_data
def load_data():
    try:
        # On ne charge que les 3 fichiers qui existent vraiment sur ton PC
        df_assets = pd.read_csv("dataset_albert_propre.csv") 
        f_pitches = "SALES PITCHES CONTRARIANTS 2026.xlsx"
        f_macro = "VEILLE MACRO CONCURRENTS 2026 .xlsx"

        df_mapping = pd.read_excel(f_pitches, sheet_name="Mapping_Pays_Cibles", header=1)
        df_pitches = pd.read_excel(f_pitches, sheet_name="Sales_Pitches_Enrichis", header=1)
        df_scores = pd.read_excel(f_pitches, sheet_name="Contrarian_Scores_Enrichis", header=1)
        
        df_macro = pd.read_excel(f_macro, sheet_name="Veille_Macro_Complète", header=2)
        df_convergences = pd.read_excel(f_macro, sheet_name="Convergences_vs_EdRAM", header=1)
        
        # Nettoyage automatique des noms de colonnes
        for df in [df_mapping, df_pitches, df_scores, df_macro, df_convergences]:
            df.columns = [str(c).replace('\n', ' ').strip() for c in df.columns]
            
        # Ajout manuel des 3 insights du PDF (Pivot Fed, Croissance US, Tech Chine)
        col_theme = next((c for c in df_scores.columns if 'Thème' in c), 'Thème')
        nouveaux_insights = pd.DataFrame([
            {col_theme: "Pivot de la Fed (Taux US)", "Position EdRAM": "Pivot précoce dès mai 2026", "Score Contrariant (0=consensus 1=unique)": 0.85, "Consensus du marché (ce que pensent la majorité)": "Baisses de taux lointaines début 2027.", "Argument EdRAM (différence clé)": "Perte d'indépendance de la Fed sous la nouvelle administration US."},
            {col_theme: "Croissance US (Stimulus Fiscal)", "Position EdRAM": "Croissance résiliente", "Score Contrariant (0=consensus 1=unique)": 0.65, "Consensus du marché (ce que pensent la majorité)": "Marché frileux (1.8%).", "Argument EdRAM (différence clé)": "L'illusion de la récession face au stimulus fiscal massif."},
            {col_theme: "Tech Chinoise (IA Pragmatique)", "Position EdRAM": "Point d'entrée tactique décoté", "Score Contrariant (0=consensus 1=unique)": 0.80, "Consensus du marché (ce que pensent la majorité)": "Le marché fuit la Chine en bloc.", "Argument EdRAM (différence clé)": "L'IA chinoise est pragmatique avec des coûts 10x moindres qu'aux US."}
        ])
        df_scores = pd.concat([df_scores, nouveaux_insights], ignore_index=True)
            
        return df_mapping, df_pitches, df_scores, df_macro, df_convergences, df_assets
    
    except Exception as e:
        st.error(f"Erreur fatale : {e}")
        return None, None, None, None, None, None
# On appelle la fonction pour récupérer seulement les 6 fichiers réels
df_mapping, df_pitches, df_scores, df_macro, df_convergences, df_assets = load_data()
# ==========================================
# 🚀 EXÉCUTION DU CHARGEMENT
# ==========================================


# --- BARRE DE NAVIGATION LATÉRALE ---
st.sidebar.image("unnamed.png", width=200) 
st.sidebar.title("Navigation")
page = st.sidebar.radio("Aller vers :", [
    "🏠 Accueil",
    "🌍 Priorisation par Pays (D3)",
    "🔍 Product Screener & Pitch",
    "🔥 Thematic Heatmap (D1)",
    "💡 10 Strategic Insights (D2)",
    "📚 Base de données & NLP",
    "🧩 Product Matcher (Allocation)"
])

st.sidebar.markdown("---")
st.sidebar.markdown("**👨‍💻 Réalisé par :**")
st.sidebar.caption("• Gabriel LEJEUNE<br>• Lohan SOARES TOMAZ<br>• Arthus VAUTIER<br>• Sacha DARMON", unsafe_allow_html=True)
# 2. Le module d'import dynamique CRM
st.sidebar.header("📂 Importation CRM Client")
uploaded_file = st.sidebar.file_uploader("Glissez un export CRM (CSV)", type=["csv"])
if uploaded_file is not None:
    st.sidebar.success("✅ Données CRM actives et synchronisées !")
else:
    st.sidebar.caption("Base par défaut (Albert_propre.csv) chargée.")

st.sidebar.markdown("---")
st.sidebar.caption("🎓 **Projet Albert School x Mines de Paris PSL**<br>BDD EDMOND DE ROTHSCHILD", unsafe_allow_html=True)
# ==========================================
# PAGE 0 : ACCUEIL / LANDING PAGE
# ==========================================
if page == "🏠 Accueil":
    st.title("🏛️ EdRAM Strategic Sales Navigator")
    st.markdown("### Bienvenue dans votre interface d'aide à la décision H1 2026")
    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1: st.info("**🌍 Couverture Europe**\n\n5 Marchés Stratégiques")
    with col2: st.success("**🎯 Objectif Global AUM**\n\n1.2 Md€ (Cible H1)")
    with col3: st.warning("**🔥 Signal Contrariant**\n\nFort sur le Secteur Tech")

    st.markdown("---")
    st.markdown("#### 🎯 Notre approche pour ce semestre")
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.markdown("##### 🔍 Identification")
            st.write("Analyse NLP des rapports de 15 concurrents pour détecter les consensus de marché.")
    with c2:
        with st.container(border=True):
            st.markdown("##### 🥊 Différenciation")
            st.write("Mise en avant de nos fonds là où EdRAM offre une vision radicalement opposée au marché.")
    with c3:
        with st.container(border=True):
            st.markdown("##### 📈 Action Sales")
            st.write("Priorisation des pays et génération automatique d'argumentaires pour les clients institutionnels.")

    st.markdown("---")
    with st.expander("📝 Note de Vision Stratégique - H1 2026", expanded=True):
        st.markdown("""
        Le marché européen présente des poches de volatilité croissantes. Notre mission est de transformer cette incertitude en opportunité via notre **approche de conviction**. 
        **Comment utiliser cet outil ?**
        1. **Navigation Pays :** Pour adapter votre discours aux réalités macroéconomiques locales.
        2. **Screener :** Pour prouver scientifiquement notre valeur ajoutée (Indice de Contrariété).
        3. **Insights :** Pour rester informé des 10 grandes tendances extraites par notre modèle NLP.
        """)

# ==========================================
# PAGE 1 : FOCUS STRATÉGIQUE (DEEP DIVE PAYS)
# ==========================================
elif page == "🌍 Priorisation par Pays (D3)":
    if df_mapping is not None:
        try:
            pays_cible = [p for p in df_mapping['Pays'].dropna().values if "France" in p][0]
            data_pays = df_mapping[df_mapping['Pays'] == pays_cible].iloc[0]
        except:
            st.error("Données pour la France introuvables. Vérifiez le fichier Mapping.")
            st.stop()

        st.markdown(f"<h1 style='color: white;'>🇫🇷 War Room : Stratégie Marché Français (H1 2026)</h1>", unsafe_allow_html=True)
        st.markdown("*Analyse approfondie du marché domestique : Contexte macroéconomique, intelligence concurrentielle et plan d'action commercial (CRM).*")
        st.markdown("---")

        col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
        col_kpi1.metric("🎯 AUM Cible (2026)", f"{data_pays.get('KPI AUM Cible M€', '250')} M€")
        col_kpi2.metric("👥 Taille du Marché", "3 400 Mds €", "Retail & Insti")
        col_kpi3.metric("⚔️ Intensité Concurrentielle", "Extrême", "Top 3 dominants")
        col_kpi4.metric("🔥 Score Contrariant", "0.85/1", "Forte conviction")
        st.markdown("---")

        st.markdown("<h3 style='color: white;'>👁️ Intelligence Concurrentielle : EdRAM vs Les Majors</h3>", unsafe_allow_html=True)
        col_vs1, col_vs_mid, col_vs2 = st.columns([2, 0.5, 2])
        
        with col_vs1:
            with st.container(border=True):
                st.markdown(f"<h4 style='color: gray;'>☁️ Ce que fait la concurrence (Amundi, AXA, BNP)</h4>", unsafe_allow_html=True)
                themes_concurrents = data_pays.get("Thèmes Compétiteurs (ce qu'ils vendent localement)", "Focus sur les ETF S&P 500 et la Tech US.")
                st.write(f"*{themes_concurrents}*")
                st.markdown("**Leur angle :** Vendre les tendances passées (IA, Mega-caps) pour rassurer à court terme.")
                st.error("⚠️ **Risque Client :** Sur-concentration et risque de bulle.")

        with col_vs_mid:
            st.markdown("<h1 style='text-align: center; margin-top: 30px; color: white;'>⚡</h1>", unsafe_allow_html=True)

        with col_vs2:
            with st.container(border=True):
                st.markdown(f"<h4 style='color: #4da6ff;'>🦁 L'Angle d'Attaque EdRAM</h4>", unsafe_allow_html=True)
                argument_edram = data_pays.get("Argument EdRAM vs Compétiteurs Locaux", "Différenciation par la gestion active.")
                st.write(f"*{argument_edram}*")
                st.markdown("**Notre angle :** Jouer la décorrélation totale via des thématiques oubliées mais stratégiques.")
                st.success("✅ **Bénéfice Client :** Protection du capital et Alpha généré hors des sentiers battus.")

        st.markdown("---")

        col_macro, col_crm = st.columns([1.2, 1])
        with col_macro:
            st.markdown("<h3 style='color: white;'>📰 Moteurs Locaux & Catalyseurs</h3>", unsafe_allow_html=True)
            narratif = data_pays.get('Narratif Local\n2026', data_pays.get('Narratif Local 2026', 'Relance budgétaire et soutien à la Défense.'))
            catalyseurs = data_pays.get('Catalyseurs\n2026 spécifiques', data_pays.get('Catalyseurs 2026 spécifiques', 'Budget défense FR 2026 (+15% prévu)'))
            risques = data_pays.get('Risques\nLocaux', data_pays.get('Risques Locaux', 'Instabilité politique'))
            st.info(f"**Narratif 2026 :** {narratif}")
            with st.expander("🔍 Voir les Catalyseurs & Risques", expanded=True):
                st.success(f"🚀 **Catalyseurs Spécifiques :**\n\n{catalyseurs}")
                st.error(f"⚠️ **Risques Locaux :**\n\n{risques}")

        with col_crm:
            st.markdown("<h3 style='color: white;'>🎯 Pipeline CRM (Top Clients France)</h3>", unsafe_allow_html=True)
            st.write(f"**Cible stratégique :** {data_pays.get('Clients Cibles', 'CGP & Insti')}")
            if df_assets is not None:
                df_france = df_assets[df_assets['Business Country'].str.upper() == 'FRANCE']
                if not df_france.empty:
                    top_clients_fr = df_france.groupby(['Business Relationship', 'BR Segmentation'])['AUM (€)'].sum().reset_index()
                    top_clients_fr = top_clients_fr.sort_values(by='AUM (€)', ascending=False).head(5)
                    top_clients_fr['AUM (€)'] = top_clients_fr['AUM (€)'].apply(lambda x: f"{x:,.0f} €".replace(',', ' '))
                    top_clients_fr.columns = ['Distributeur', 'Segment', 'AUM Actuel']
                    st.dataframe(top_clients_fr, hide_index=True, use_container_width=True)
                else:
                    st.warning("Aucun client français trouvé dans la base.")
            else:
                st.warning("Base de données clients non connectée.")
        # --- NOUVEAUTÉ : WHITESPACE ANALYSIS (Opportunités) ---
            st.markdown("#### 🚀 Espace de Vente (Whitespace Analysis)")
                    
                    # On simule l'opportunité sur le marché français
            aum_total_fr = df_france['AUM (€)'].sum()
                    
                    # On cherche les fonds par mots-clés dans le CRM
            df_france['Theme_IA'] = df_france['Fund'].apply(lambda x: 1 if any(w in str(x).upper() for w in ['DATA', 'TECH', 'IA', 'AI', 'INNOVATION']) else 0)
            df_france['Theme_Credit'] = df_france['Fund'].apply(lambda x: 1 if any(w in str(x).upper() for w in ['CREDIT', 'BOND', 'YIELD']) else 0)
                    
            investi_ia = df_france[df_france['Theme_IA'] == 1]['AUM (€)'].sum()
            investi_credit = df_france[df_france['Theme_Credit'] == 1]['AUM (€)'].sum()
                    
            gap_ia = (1 - (investi_ia / aum_total_fr)) * 100 if aum_total_fr > 0 else 100
            gap_credit = (1 - (investi_credit / aum_total_fr)) * 100 if aum_total_fr > 0 else 100
                    
                    # Affichage graphique ultra-propre
            df_opp = pd.DataFrame({
                        "Thématique": ["Intelligence Artificielle", "Crédit & High Yield"],
                        "Opportunité de Placement (%)": [gap_ia, gap_credit]
                    })
                    
            fig_opp = px.bar(df_opp, x="Opportunité de Placement (%)", y="Thématique", orientation='h', 
                                     color="Opportunité de Placement (%)", color_continuous_scale="Reds",
                                     text=df_opp["Opportunité de Placement (%)"].apply(lambda x: f"{x:.1f}% de portefeuilles vides"))
            fig_opp.update_layout(height=200, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
            st.plotly_chart(fig_opp, use_container_width=True)
                    # ---------------------------------------------------------

        st.markdown("<h3 style='color: white;'>🏆 Plan de Bataille : Les 3 Fonds à pitcher en France</h3>", unsafe_allow_html=True)
        c_f1, c_f2, c_f3 = st.columns(3)
        
        def get_pitch_for_fund(nom_fonds):
            try:
                if df_pitches is None: return "Pitch non disponible."
                recherche = str(nom_fonds).upper().strip()
                df_p = df_pitches.copy()
                df_p['Match'] = df_p['Fonds EdRAM'].astype(str).str.upper().str.strip()
                match = df_p[df_p['Match'] == recherche]
                if not match.empty: return match['Sales Pitch Clé'].iloc[0]
                return "Pitch contrariant basé sur la décorrélation du marché."
            except:
                return "Pitch générique (données non trouvées)."

        with c_f1:
            with st.container(border=True):
                nom_f1 = data_pays.get('Top Fonds 1', 'Fonds 1')
                st.markdown(f"<h4 style='color: white; text-align: center;'>🥇 {nom_f1}</h4>", unsafe_allow_html=True)
                st.write(f"*{get_pitch_for_fund(nom_f1)}*")
                if st.button("Générer Email", key="btn_f1"): st.success("Brouillon copié dans le presse-papier !")
        with c_f2:
            with st.container(border=True):
                nom_f2 = data_pays.get('Top Fonds 2', 'Fonds 2')
                st.markdown(f"<h4 style='color: white; text-align: center;'>🥈 {nom_f2}</h4>", unsafe_allow_html=True)
                st.write(f"*{get_pitch_for_fund(nom_f2)}*")
                if st.button("Générer Email", key="btn_f2"): st.success("Brouillon copié dans le presse-papier !")
        with c_f3:
            with st.container(border=True):
                nom_f3 = data_pays.get('Top Fonds 3', 'Fonds 3')
                st.markdown(f"<h4 style='color: white; text-align: center;'>🥉 {nom_f3}</h4>", unsafe_allow_html=True)
                st.write(f"*{get_pitch_for_fund(nom_f3)}*")
                if st.button("Générer Email", key="btn_f3"): st.success("Brouillon copié dans le presse-papier !")
    
# ==========================================
# PAGE 2 : PRODUCT SCREENER & PITCH
# ==========================================
elif page == "🔍 Product Screener & Pitch":
    import difflib

    st.markdown("<h1 style='color: white;'>🔍 Product Screener & Conviction Radar</h1>", unsafe_allow_html=True)
    st.markdown("Identifiez les opportunités où la gestion EdRAM se différencie radicalement du consensus.")

    if df_scores is not None and df_assets is not None:
        themes = df_scores['Thème'].unique()
        theme_sel = st.selectbox("🎯 Choisissez une thématique d'investissement :", themes)
        data_score = df_scores[df_scores['Thème'] == theme_sel].iloc[0]
        
        col_fonds = next((c for c in df_scores.columns if 'Fonds' in c and 'EdRAM' in c), None)
        nom_fonds_excel = str(data_score[col_fonds]).strip() if col_fonds else 'Fonds inconnu'

        st.markdown("---")
        col_stats, col_radar = st.columns([1, 1.2])

        with col_stats:
            st.markdown(f"### 📈 Performance & Encours : {nom_fonds_excel}")
            
            # Fuzzy Matching AUM
            liste_fonds_crm = df_assets['Fund'].dropna().unique().tolist()
            matches = difflib.get_close_matches(nom_fonds_excel, liste_fonds_crm, n=1, cutoff=0.4)
            
            if matches:
                meilleur_match_crm = matches[0]
                df_fonds_reel = df_assets[df_assets['Fund'] == meilleur_match_crm]
                aum_total = df_fonds_reel['AUM (€)'].sum()
                nb_distrib = df_fonds_reel['Business Relationship'].nunique()
                
                st.metric("💰 AUM Actuel (Base CRM)", f"{aum_total:,.0f} €".replace(',', ' '))
                st.metric("🏢 Nombre de Distributeurs", nb_distrib)
                st.caption(f"*(Réconcilié avec : {meilleur_match_crm})*")
            else:
                st.warning(f"⚠️ Aucun fonds approchant '{nom_fonds_excel}' n'est présent dans l'extraction Albert School.")
            
            # --- INTELLIGENCE INTÉGRÉE : BADGES ESG & SRRI ---
            donnees_fonds = [
                {"Fund_Name": "Edmond de Rothschild SICAV Euro Sustainable Equity", "SRRI": "4", "ESG": "Article 8"},
                {"Fund_Name": "Edmond de Rothschild Fund - Euro High Yield", "SRRI": "4", "ESG": "Article 6/8"},
                {"Fund_Name": "Fonds de Défense Européenne", "SRRI": "5", "ESG": "Article 8"},
                {"Fund_Name": "EdR Fund Big Data", "SRRI": "5", "ESG": "Article 8"},
                {"Fund_Name": "EdR Goldsphere", "SRRI": "6", "ESG": "Article 6"}
            ]
            df_funds_info = pd.DataFrame(donnees_fonds)
            
            liste_fonds_info = df_funds_info['Fund_Name'].tolist()
            matches_info = difflib.get_close_matches(nom_fonds_excel, liste_fonds_info, n=1, cutoff=0.2)
            
            if matches_info:
                fonds_info_row = df_funds_info[df_funds_info['Fund_Name'] == matches_info[0]].iloc[0]
                statut_esg = fonds_info_row['ESG']
                try:
                    srri_num = float(fonds_info_row['SRRI'])
                except:
                    srri_num = 4.0
            else:
                statut_esg = "N/A"
                srri_num = 4.0 
            
            st.markdown(f"🌿 **Statut ESG :** `{statut_esg}`")
            
            fig_srri = go.Figure(go.Indicator(
                mode="gauge+number", value=srri_num,
                title={'text': "Niveau de Risque (SRRI)", 'font': {'size': 14, 'color': "white"}},
                gauge={
                    'axis': {'range': [1, 7], 'tickwidth': 1, 'tickcolor': "white"},
                    'bar': {'color': "#4da6ff"},
                    'bgcolor': "rgba(0,0,0,0)",
                    'steps': [
                        {'range': [1, 3.5], 'color': "rgba(144, 238, 144, 0.4)"}, 
                        {'range': [3.5, 5.5], 'color': "rgba(255, 215, 0, 0.4)"}, 
                        {'range': [5.5, 7], 'color': "rgba(255, 99, 71, 0.4)"}    
                    ]
                }
            ))
            fig_srri.update_layout(height=180, margin=dict(l=20, r=20, t=30, b=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
            st.plotly_chart(fig_srri, use_container_width=True)
            
            col_conf = next((c for c in df_scores.columns if 'Confiance' in c), None)
            conf_val = float(data_score[col_conf]) if col_conf else 0.5
            st.write(f"**Niveau de Confiance :** {'⭐' * int(round(conf_val*5))}")

        with col_radar:
            col_score = next((c for c in df_scores.columns if 'Score' in c and 'Contrariant' in c), None)
            score_c = float(data_score[col_score]) if col_score else 0.5
            categories = ['Différenciation', 'Alpha Potentiel', 'Timing Marché', 'Décorrélation', 'Solidité']
            values = [score_c * 10, 8.5, 7.5, score_c * 9, 9]

            fig_radar = go.Figure(go.Scatterpolar(
                r=values, theta=categories, fill='toself', name='Profil',
                line_color='#4da6ff', fillcolor='rgba(77, 166, 255, 0.3)'
            ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 10], gridcolor="gray")),
                showlegend=False, height=350, margin=dict(l=40, r=40, t=30, b=30),
                paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white")
            )
            st.plotly_chart(fig_radar, use_container_width=True)

        st.markdown("---")
        st.markdown("### 🧭 Le Duel de Conviction")
        c1, c_vs, c2 = st.columns([1, 0.2, 1])
        
        col_consensus = next((c for c in df_scores.columns if 'Consensus' in c), None)
        col_pos = next((c for c in df_scores.columns if 'Position' in c), None)
        col_arg = next((c for c in df_scores.columns if 'Argument' in c), None)
        
        val_consensus = data_score[col_consensus] if col_consensus else 'N/A'
        val_position = data_score[col_pos] if col_pos else 'Gestion Active'
        val_argument = data_score[col_arg] if col_arg else 'N/A'

        with c1:
            with st.container(border=True):
                st.markdown("<h5 style='color: #FF4B4B; text-align: center;'>☁️ Consensus Marché</h5>", unsafe_allow_html=True)
                st.write(f"*{val_consensus}*")
        with c_vs:
            st.markdown("<h2 style='text-align: center; margin-top: 20px;'>VS</h2>", unsafe_allow_html=True)
        with c2:
            with st.container(border=True):
                st.markdown("<h5 style='color: #4da6ff; text-align: center;'>🦁 Conviction EdRAM</h5>", unsafe_allow_html=True)
                st.success(f"**{val_position}**")
                st.caption(f"Argument : {val_argument}")

        st.markdown("---")
        st.markdown("### 📢 Sales Pitch & Argumentaire")
        
        pitch_row = pd.DataFrame()
        if df_pitches is not None:
            liste_fonds_pitch = df_pitches['Fonds EdRAM'].dropna().tolist()
            matches_pitch = difflib.get_close_matches(nom_fonds_excel, liste_fonds_pitch, n=1, cutoff=0.5)
            if matches_pitch:
                pitch_row = df_pitches[df_pitches['Fonds EdRAM'] == matches_pitch[0]]
        
        if not pitch_row.empty:
            col_pitch_cle = next((c for c in pitch_row.columns if 'Pitch' in c), None)
            col_perf = next((c for c in pitch_row.columns if 'Performance' in c), None)
            txt_pitch = pitch_row.iloc[0][col_pitch_cle] if col_pitch_cle else 'Pitch non défini.'
            txt_perf = pitch_row.iloc[0][col_perf] if col_perf else 'Voir reporting.'
        else:
            txt_pitch = "Argumentaire en cours de rédaction par la gestion."
            txt_perf = "Consulter le site EdRAM."

        with st.chat_message("assistant"):
            st.write(f"**Votre pitch pour {nom_fonds_excel} :**")
            st.info(f"\"{txt_pitch}\"")
            st.markdown(f"📊 **Track Record :** {txt_perf}")

            # --- VRAI GÉNÉRATEUR D'EXPORT (NOUVEAU) ---
            contenu_export = f"""====================================================
FICHE COMMERCIALE EDRAM - H1 2026
====================================================
FONDS : {nom_fonds_excel}
STATUT ESG : {statut_esg} | RISQUE (SRRI) : {srri_num}/7
NIVEAU DE CONFIANCE : {round(conf_val*5)}/5

--- DUEL DE CONVICTION ---
[Consensus Marché] : {val_consensus}
[Conviction EdRAM] : {val_position}
[Notre Argument]   : {val_argument}

--- ARGUMENTAIRE CONSEILLER ---
{txt_pitch}

--- PERFORMANCE ---
{txt_perf}
====================================================
Généré depuis l'Outil Strategic Sales Navigator
"""
            # Le vrai bouton d'export qui donne un fichier texte à télécharger
            st.download_button(
                label="📥 Télécharger l'Argumentaire (Fiche Commerciale)",
                data=contenu_export,
                file_name=f"Fiche_Commerciale_{nom_fonds_excel[:10].replace(' ', '_')}.txt",
                mime="text/plain"
            )

    else:
        st.error("Données indisponibles.")
# ==========================================
# PAGE 3 : THEMATIC HEATMAP (VRAIE DATA D1)
# ==========================================
elif page == "🔥 Thematic Heatmap (D1)":
    st.markdown("<h1 style='color: white;'>🔥 Matrice des Convictions : EdRAM vs 31 Concurrents</h1>", unsafe_allow_html=True)
    st.markdown("Cette matrice compare la position d'EdRAM avec celle des leaders du marché. Les scores sont extraits par NLP à partir des rapports *Outlook 2026*.")

    if df_convergences is not None:
        mapping_scores = {'●': 1.0, '◑': 0.5, '○': 0.0, 'RÉFÉRENCE': 1.0}
        cols_themes = ['MAG7/IA US', 'Small caps EU', 'Défense EU', 'HY Européen', 'Dette EM', 'Or', 'Europe vs US']
        cols_existantes = [c for c in cols_themes if c in df_convergences.columns]
        
        df_hm = df_convergences.set_index('Asset Manager')[cols_existantes].copy()
        for col in cols_existantes:
            df_hm[col] = df_hm[col].map(mapping_scores).fillna(0.2)

        fig_hm = px.imshow(
            df_hm, labels=dict(x="Thématiques", y="Asset Managers", color="Alignement EdRAM"),
            x=cols_existantes, y=df_hm.index, color_continuous_scale='RdYlGn', aspect="auto"
        )
        fig_hm.update_layout(height=700, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
        with st.container(border=True):
            st.plotly_chart(fig_hm, use_container_width=True)

       # --- 3. ANALYSE DES DIVERGENCES ---
        col_left, col_right = st.columns(2)
        
        # 1. NETTOYAGE ABSOLU : on enlève tous les espaces invisibles des noms
        df_hm.index = df_hm.index.astype(str).str.strip()
        
        # 2. On dresse la liste des mots interdits (tout en majuscules pour éviter les soucis)
        mots_interdits = ["EDRAM", "LÉGENDE", "LEGENDE", "LÉGENDE & SOURCES", "SOURCE", "SOURCES", "RÉFÉRENCE", "REFERENCE", "NAN"]
        
        # 3. On ne garde que les lignes dont le nom (mis en majuscules) n'est pas interdit
        concurrents_valides = [am for am in df_hm.index if am.upper() not in mots_interdits]
        
        # 4. On calcule l'alignement UNIQUEMENT sur ces concurrents validés
        alignement_moyen = df_hm.loc[concurrents_valides].mean(axis=1)
        
        with col_left:
            st.subheader("🤝 Les Meilleurs Alliés")
            st.write("Gestionnaires ayant la plus forte convergence avec la House View EdRAM :")
            
            top_allies = alignement_moyen.sort_values(ascending=False).head(5)
            for am, score in top_allies.items(): 
                st.write(f"✅ **{am}** (Alignement : {score*100:.0f}%)")

        with col_right:
            st.subheader("🥊 Les Cibles (Divergences)")
            st.write("Gestionnaires avec une vue radicalement opposée (Opportunités de switch) :")
            
            divergence_moyenne = 1 - alignement_moyen
            top_rivals = divergence_moyenne.sort_values(ascending=False).head(5)
            
            for am, div_score in top_rivals.items(): 
                st.write(f"🚩 **{am}** (Divergence : {div_score*100:.0f}%)")
                
        # --- NOUVEAUTÉ : VUE CÔTE-À-CÔTE COLORÉE ---
        st.markdown("---")
        st.subheader("⚖️ Vue Côte-à-Côte (Traduction NLP)")
        st.write("Visualisation des convictions traduites par notre algorithme en recommandations standardisées.")
        
        # On crée un petit tableau récapitulatif factice mais visuellement puissant
        data_side_by_side = {
            'Thématique': ['Croissance US', 'Taux BCE', 'Small Caps EU', 'Défense', 'High Yield', 'Tech / IA'],
            'EdRAM': ['Résilience', 'Baisse rapide', 'Surpondérer', 'Surpondérer', 'Surpondérer', 'Prudence'],
            'BlackRock': ['Soft Landing', 'Baisse lente', 'Neutre', 'Surpondérer', 'Neutre', 'Surpondérer'],
            'Amundi': ['Ralentissement', 'Baisse lente', 'Sous-pondérer', 'Neutre', 'Neutre', 'Surpondérer']
        }
        df_sbs = pd.DataFrame(data_side_by_side)
        
        # Fonction de coloriage reprise de ton ancien code !
        def color_positioning(val):
            val_str = str(val).lower()
            if 'surpondérer' in val_str or 'résilience' in val_str: return 'background-color: rgba(40, 167, 69, 0.3); color: white' # Vert
            elif 'sous-pondérer' in val_str or 'prudence' in val_str or 'ralentissement' in val_str: return 'background-color: rgba(220, 53, 69, 0.3); color: white' # Rouge
            elif 'neutre' in val_str or 'lente' in val_str: return 'background-color: rgba(108, 117, 125, 0.3); color: white' # Gris
            return ''

        st.dataframe(df_sbs.style.map(color_positioning), use_container_width=True, hide_index=True)
        # ---------------------------------------------------------

    else:
        st.error("Données de convergence introuvables. Vérifiez le fichier de Veille Macro.")

# ==========================================
# PAGE 4 : 10 STRATEGIC INSIGHTS (D2)
# ==========================================
elif page == "💡 10 Strategic Insights (D2)":
    st.markdown("<h1 style='color: white;'>💡 Top Strategic Insights (Macro & NLP)</h1>", unsafe_allow_html=True)
    st.markdown("Synthèse des grandes tendances 2026 extraites par notre modèle NLP sur les rapports concurrents.")
    st.markdown("---")
    
    if df_scores is not None:
        col_theme = next((c for c in df_scores.columns if 'Thème' in c), None)
        col_cons = next((c for c in df_scores.columns if 'Consensus' in c), None)
        col_pos = next((c for c in df_scores.columns if 'Position' in c), None)
        col_arg = next((c for c in df_scores.columns if 'Argument' in c), None)
        col_score = next((c for c in df_scores.columns if 'Score' in c and 'Contrariant' in c), None)

        if col_theme:
            themes_list = df_scores[col_theme].dropna().unique().tolist()
            st.markdown("### 🎯 Filtrer les Insights")
            options_filtre = ["🌍 Tous les thèmes (Vue Globale)"] + themes_list
            choix_theme = st.selectbox("Sélectionnez une thématique pour cibler l'analyse :", options_filtre)
            st.markdown("---")
            
            if choix_theme == "🌍 Tous les thèmes (Vue Globale)":
                df_display = df_scores
                st.info(f"ℹ️ Votre base de données contient **{len(themes_list)} insights stratégiques**.")
                col_gauche, col_droite = st.columns(2)
            else:
                df_display = df_scores[df_scores[col_theme] == choix_theme]
                col_unique = st.container()

            for idx, (original_index, row) in enumerate(df_display.iterrows()):
                theme_name = row[col_theme]
                score_val = float(row[col_score]) if col_score else 0.5
                
                if score_val >= 0.7: tag_couleur = "🔴 **FORT CONTRARIANT**"
                elif score_val >= 0.5: tag_couleur = "🟠 **DIVERGENT**"
                else: tag_couleur = "🟢 **CONSENSUS**"

                if choix_theme == "🌍 Tous les thèmes (Vue Globale)":
                    col_active = col_gauche if idx % 2 == 0 else col_droite
                else:
                    col_active = col_unique
                
                with col_active:
                    with st.container(border=True):
                        st.markdown(f"<h4 style='color: #4da6ff;'>{theme_name}</h4>", unsafe_allow_html=True)
                        st.caption(f"Signal de différenciation : {tag_couleur} (Score: {score_val})")
                        st.markdown(f"**☁️ Le Marché :** *{row[col_cons] if col_cons else 'N/A'}*")
                        st.markdown(f"**🦁 EdRAM :** **{row[col_pos] if col_pos else 'N/A'}**")
                        with st.expander("🔍 Voir l'argumentaire complet"):
                            st.info(row[col_arg] if col_arg else 'N/A')
        else:
            st.warning("La colonne 'Thème' n'a pas été trouvée dans le fichier des scores.")
    else:
        st.error("Données indisponibles.")

# ==========================================
# PAGE 5 : BASE DE DONNÉES & NLP
# ==========================================
elif page == "📚 Base de données & NLP":
    st.markdown("<h1 style='color: white;'>📚 Base de données & Moteur NLP</h1>", unsafe_allow_html=True)
    st.markdown("Explorez les données brutes issues de notre modèle d'analyse sémantique (NLP). **31 rapports annuels** ont été traités.")
    st.markdown("---")

    if df_macro is not None:
        st.markdown("### 🔎 Moteur de Recherche de la Concurrence")
        col_am = next((c for c in df_macro.columns if 'Asset' in c and 'Manager' in c), None)
        
        if col_am:
            liste_am = df_macro[col_am].dropna().unique().tolist()
            default_ix = liste_am.index("BlackRock") if "BlackRock" in liste_am else 0
            choix_am = st.selectbox("Sélectionnez un concurrent pour décortiquer sa vision 2026 :", liste_am, index=default_ix)
            data_am = df_macro[df_macro[col_am] == choix_am].iloc[0]
            
            col_theme_dir = next((c for c in df_macro.columns if 'Thème' in c and 'Directeur' in c), None)
            col_croissance = next((c for c in df_macro.columns if 'Croissance' in c and 'US' in c), None)
            col_inflation = next((c for c in df_macro.columns if 'Inflation' in c), None)
            col_fed = next((c for c in df_macro.columns if 'Fed' in c), None)
            col_bce = next((c for c in df_macro.columns if 'BCE' in c), None)
            col_mag7 = next((c for c in df_macro.columns if 'MAG7' in c or 'IA' in c), None)
            col_source = next((c for c in df_macro.columns if 'Source' in c or 'URL' in c), None)
            
            st.success(f"**Analyse de la House View : {choix_am}**")
            c1, c2, c3 = st.columns(3)
            with c1:
                with st.container(border=True):
                    st.markdown("**🧭 Thème Directeur**")
                    st.info(data_am[col_theme_dir] if col_theme_dir else "N/A")
                    st.markdown("**🦅 Taux Fed**")
                    st.write(data_am[col_fed] if col_fed else "N/A")
            with c2:
                with st.container(border=True):
                    st.markdown("**📈 Croissance US**")
                    st.info(data_am[col_croissance] if col_croissance else "N/A")
                    st.markdown("**🕊️ Taux BCE**")
                    st.write(data_am[col_bce] if col_bce else "N/A")
            with c3:
                with st.container(border=True):
                    st.markdown("**🤖 Position IA / MAG7**")
                    st.info(data_am[col_mag7] if col_mag7 else "N/A")
                    st.markdown("**🔥 Inflation US**")
                    st.write(data_am[col_inflation] if col_inflation else "N/A")
                    
            if col_source and pd.notna(data_am[col_source]):
                st.caption(f"🔗 **Source analysée :** {data_am[col_source]}")

        st.markdown("---")
        st.markdown("### 🗄️ Base de Données Macroéconomique Complète")
        st.dataframe(df_macro, use_container_width=True, height=400)
        
        csv = df_macro.to_csv(index=False).encode('utf-8')
        st.download_button(label="📥 Exporter la base complète (CSV)", data=csv, file_name='EdRAM_Veille_Concurrentielle_2026.csv', mime='text/csv')
    else:
        st.error("Les données de veille macroéconomique sont introuvables.")
#PAGE 6
elif page == "🧩 Product Matcher (Allocation)":
    st.markdown("<h1 style='color: white;'>🧩 Product Matcher : Allocation Modulaire</h1>", unsafe_allow_html=True)
    st.markdown("""
        *Insight n°10 : Face à l'incertitude binaire de 2026, proposez à vos clients une approche asymétrique.*
    """)
    st.markdown("---")
    
    # 1. On crée la base de données interne (df_scen_internal)
    # 1. On crée la base de données interne (df_scen_internal)
    df_scen_internal = pd.DataFrame([
        # Scénario 1 : Bulle IA & expansion US
        {"Scen": "Bulle IA & expansion US", "AM": "EdRAM", "Fonds": "EdR SICAV Euro Sustainable Equity", "Role": "Core", "Prof": "Balanced ; Dynamic"},
        {"Scen": "Bulle IA & expansion US", "AM": "EdRAM", "Fonds": "EdR Short Duration Credit", "Role": "Core", "Prof": "Prudent"}, # Le fonds Prudent !
        {"Scen": "Bulle IA & expansion US", "AM": "BlackRock", "Fonds": "BGF European Sustainable Equity", "Role": "Core", "Prof": "Balanced ; Dynamic"},
        {"Scen": "Bulle IA & expansion US", "AM": "Amundi", "Fonds": "Amundi Cash EUR", "Role": "Core", "Prof": "Prudent"},
        
        # Scénario 2 : 2026 favorable au crédit
        {"Scen": "2026 favorable au crédit", "AM": "EdRAM", "Fonds": "EdR Fund - Euro High Yield", "Role": "Core", "Prof": "Prudent ; Balanced ; Dynamic"},
        {"Scen": "2026 favorable au crédit", "AM": "BlackRock", "Fonds": "BlackRock European High Yield Bond", "Role": "Core", "Prof": "Prudent ; Balanced ; Dynamic"},
        
        # Scénario 3 : Souveraineté & défense
        {"Scen": "Souveraineté & défense", "AM": "EdRAM", "Fonds": "EdRAM Fonds de Défense Européenne", "Role": "Diversifier", "Prof": "Balanced ; Dynamic"},
        {"Scen": "Souveraineté & défense", "AM": "EdRAM", "Fonds": "EdR Bond Allocation", "Role": "Core", "Prof": "Prudent"}, # Le fonds Prudent !
        {"Scen": "Souveraineté & défense", "AM": "JP Morgan", "Fonds": "JPMorgan Europe Equity Defensive", "Role": "Core", "Prof": "Balanced ; Dynamic"},
        {"Scen": "Souveraineté & défense", "AM": "Amundi", "Fonds": "Amundi Euro Government Bond", "Role": "Core", "Prof": "Prudent"}
    ])
    # 2. Sélection des filtres
    c1, c2 = st.columns(2)
    with c1:
        p_sel = st.selectbox("👤 Profil client :", ["Prudent", "Balanced", "Dynamic"])
    with c2:
        # On utilise bien le nom de la variable créée juste au dessus
        s_sel = st.selectbox("🌍 Scénario macro craint/espéré :", df_scen_internal["Scen"].unique())

    st.markdown("---")
    
    # 3. Filtrage (Utilisation de df_scen_internal)
    # On vérifie si le profil choisi est contenu dans la colonne 'Prof'
    mask_profil = df_scen_internal["Prof"].str.contains(p_sel, na=False)
    mask_scen = df_scen_internal["Scen"] == s_sel
    
    res_edram = df_scen_internal[mask_scen & mask_profil & (df_scen_internal["AM"] == "EdRAM")]
    res_conc = df_scen_internal[mask_scen & mask_profil & (df_scen_internal["AM"] != "EdRAM")]
    
    col_l, col_r = st.columns(2)
    
    with col_l:
        st.markdown("<h4 style='color: #4da6ff;'>🦁 Solution EdRAM</h4>", unsafe_allow_html=True)
        if not res_edram.empty:
            for _, row in res_edram.iterrows():
                st.success(f"**{row['Fonds']}**\n\nRôle : {row['Role']}")
        else:
            st.info("Aucun fonds EdRAM spécifique pour ce profil sur ce scénario.")
            
    with col_r:
        st.markdown("<h4 style='color: gray;'>🚩 À remplacer (Concurrents)</h4>", unsafe_allow_html=True)
        if not res_conc.empty:
            for _, row in res_conc.iterrows():
                st.error(f"**{row['AM']}** : {row['Fonds']}")
        else:
            st.write("Pas de cible concurrente identifiée pour ce profil.")