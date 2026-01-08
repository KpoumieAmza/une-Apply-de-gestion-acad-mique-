import streamlit as st


# ==========================
# CONFIGURATION GLOBALE
# ==========================
st.set_page_config(
    page_title="SmartENSPD",
    page_icon="🎓",
    layout="wide"
)

# ==========================
# STYLE CSS
# ==========================
st.markdown("""
<style>
.title {
    font-size: 42px;
    font-weight: 700;
    color: #1B3A57;
    text-align: center;
}
.subtitle {
    font-size: 20px;
    text-align: center;
    color: #555;
}
.center {
    display: flex;
    justify-content: center;
}
.box {
    background-color: #F8F9FA;
    padding: 25px;
    border-radius: 12px;
    text-align: center;
    border: 1px solid #E0E0E0;
}
</style>
""", unsafe_allow_html=True)

# ==========================
# SIDEBAR NAVIGATION
# ==========================
st.sidebar.title("📌 Navigation")
page = st.sidebar.radio(
    "Aller à :",
    ["🏠 Accueil", "📊 Analyse", "🤖 Prédiction"]
)

# ==========================
# PAGE ACCUEIL
# ==========================
if page == "🏠 Accueil":

    st.markdown('<div class="center">', unsafe_allow_html=True)
    st.image("imgLog/log.png", width=180)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<p class="title">SmartENSPD</p>', unsafe_allow_html=True)

    st.markdown("""
    <p class="subtitle">
    Bienvenue sur <strong>SmartENSPD</strong>, une plateforme intelligente
    d’analyse et de prédiction académique basée sur le Machine Learning.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.write(
        """
        🎯 **Objectifs de l’application**
        
        - Analyser les performances académiques des étudiants  
        - Identifier les facteurs clés de réussite  
        - Prédire les risques d’échec académique  
        - Aider à la prise de décision pédagogique  
        """
    )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("### 🚀 Commencer")

if 'page' not in st.session_state:
    st.session_state.page = 'my_pp'

# Fonctions pour changer de page


def go_to_page1():
    st.session_state.page = 'page1'


# Navigation avec boutons
st.sidebar.button("Page 1", on_click=go_to_page1)
