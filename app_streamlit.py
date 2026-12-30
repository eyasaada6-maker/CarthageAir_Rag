
import html
import uuid

import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.types import Command

from assistant_carthage_air.outils import BASE, connecter_db
from assistant_carthage_air.graphe import app
from dashboard import charger_dashboard, lister_passagers


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Carthage Air - Assistant virtuel",
    page_icon="✈️",
    layout="wide"
)


# ============================================================
# DESIGN CSS
# ============================================================

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --marine: #0b2545;
    --bleu: #13477d;
    --rouge: #c8102e;
    --rouge-fonce: #a30d25;
    --fond: #f5f7fb;
    --bordure: #e3e8f0;
    --texte: #1c2736;
    --texte-doux: #5d6b7e;
}

html, body, .stApp, .stApp p, .stApp li, .stApp h1,
.stApp h2, .stApp h3, .stApp button, .stApp textarea {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--fond);
    color: var(--texte);
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 5rem;
}

.hero {
    background: linear-gradient(135deg, var(--marine) 0%, var(--bleu) 100%);
    border-bottom: 4px solid var(--rouge);
    border-radius: 16px;
    padding: 30px 34px;
    margin-bottom: 26px;
    box-shadow: 0 10px 30px rgba(11, 37, 69, 0.18);
}

.stApp .hero h1 {
    color: #ffffff !important;
    font-size: 1.9rem;
    font-weight: 700;
    margin: 0 0 8px 0;
    padding: 0;
}

.stApp .hero p {
    color: #d7e3f4 !important;
    margin: 0;
    line-height: 1.6;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b2545 0%, #081a31 100%);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
    padding-bottom: 1.5rem;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #ffffff !important;
}

section[data-testid="stSidebar"] h3 {
    font-size: 0.98rem;
    font-weight: 700;
    margin-top: 8px;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #d7e3f4 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.18);
}

section[data-testid="stSidebar"] button {
    width: 100%;
    text-align: left;
    border-radius: 10px;
    padding: 8px 12px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.18);
    color: #ffffff !important;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] button:hover {
    background: var(--rouge) !important;
    border-color: var(--rouge) !important;
    color: #ffffff !important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] {
    border: 1px solid rgba(255,255,255,0.20);
    border-radius: 10px;
    background: rgba(255,255,255,0.06) !important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] details,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] p,
section[data-testid="stSidebar"] [data-testid="stExpander"] li,
section[data-testid="stSidebar"] [data-testid="stExpander"] span,
section[data-testid="stSidebar"] [data-testid="stExpander"] strong,
section[data-testid="stSidebar"] [data-testid="stExpander"] label {
    color: #eaf1fb !important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] li::marker {
    color: #c8102e !important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}

/* CHAT */

div[data-testid="stChatMessage"] {
    background: #ffffff;
    border: 1px solid var(--bordure);
    border-radius: 14px;
    padding: 14px 18px;
    box-shadow: 0 2px 8px rgba(11, 37, 69, 0.05);
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li,
div[data-testid="stChatMessage"] td,
div[data-testid="stChatMessage"] th {
    color: var(--texte);
}

/* BOUTONS */

.stApp .block-container button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
    transition: all 0.2s ease;
}

.stApp .block-container button[kind="primary"] {
    background: var(--rouge);
    border: 1px solid var(--rouge);
    color: #ffffff;
}

.stApp .block-container button[kind="primary"]:hover {
    background: var(--rouge-fonce);
    border-color: var(--rouge-fonce);
}

/* CARTES */

.carte {
    background: #ffffff;
    border: 1px solid var(--bordure);
    border-radius: 14px;
    padding: 12px 22px;
    margin-bottom: 16px;
    box-shadow: 0 4px 16px rgba(11, 37, 69, 0.08);
}

div[data-testid="stBottom"] > div,
div[data-testid="stBottomBlockContainer"] {
    background: var(--fond);
}

div[data-testid="stChatInput"] {
    border-radius: 14px;
    box-shadow: 0 4px 16px rgba(11, 37, 69, 0.10);
}
</style>
"""

st.markdown(STYLE, unsafe_allow_html=True)


# ============================================================
# INITIALISATION DE LA SESSION
# ============================================================

defaults = {
    "messages": [],
    "thread_id": str(uuid.uuid4()),
    "question_en_attente": None,
    "confirmation_en_attente": None,
    "page": "assistant",
    "passager_dashboard": "",
    "passager_valide": False,
    "message_selection": ""
}

for cle, valeur in defaults.items():
    if cle not in st.session_state:
        st.session_state[cle] = valeur


def obtenir_config():
    """Configuration LangGraph de la conversation courante."""

    return {
        "configurable": {
            "thread_id": st.session_state.thread_id,
            "passager_id": st.session_state.passager_dashboard
        }
    }


# ============================================================
# FONCTIONS DU CHATBOT
# ============================================================

def enregistrer_resultat_graphe(resultat):
    """Met à jour l'historique et détecte une éventuelle interruption."""

    st.session_state.messages = resultat.get("messages", [])

    interruptions = resultat.get("__interrupt__", [])

    if interruptions:
        st.session_state.confirmation_en_attente = interruptions[0].value
    else:
        st.session_state.confirmation_en_attente = None


def envoyer_question(question):
    """Envoie une question et vérifie si le graphe est interrompu."""

    if (
        not st.session_state.passager_valide
        or not st.session_state.passager_dashboard
    ):
        st.warning("Veuillez sélectionner un passager valide.")
        return False

    try:
        with st.spinner("Carthage Air réfléchit..."):

            print("\n========== VERIFICATION BASE STREAMLIT ==========")
            print("Base utilisée :", BASE)
            print(
                "Passager sélectionné :",
                st.session_state.passager_dashboard
            )

            conn = connecter_db()

            try:
                billet = conn.execute(
                    """
                    SELECT
                        b.id,
                        b.passager_id,
                        b.famille,
                        b.prix_paye,
                        b.statut,
                        v.numero,
                        v.date_depart
                    FROM billets b
                    JOIN vols v ON b.vol_id = v.id
                    WHERE b.id = ?
                    """,
                    ("BTEST001",)
                ).fetchone()

                print(
                    "Billet BTEST001 :",
                    dict(billet) if billet else "INTROUVABLE"
                )

            finally:
                conn.close()

            print("==================================================\n")

            resultat = app.invoke(
                {"messages": [HumanMessage(content=question)]},
                config=obtenir_config()
            )

        print("\n========== DIAGNOSTIC STREAMLIT ==========")
        print("Clés du résultat :", resultat.keys())
        print("Messages :", resultat.get("messages", []))
        print("Interruptions :", resultat.get("__interrupt__", []))
        print("==========================================\n")

        enregistrer_resultat_graphe(resultat)
        return True

    except Exception as e:
        st.error("Une erreur est survenue pendant le traitement.")
        st.exception(e)
        return False


def reprendre_apres_confirmation(decision):
    """Reprend le même graphe après la décision humaine."""

    try:
        with st.spinner("Traitement de votre décision..."):

            resultat = app.invoke(
                Command(resume=decision),
                config=obtenir_config()
            )

        enregistrer_resultat_graphe(resultat)
        return True

    except Exception as e:
        st.error("Impossible de reprendre la conversation.")
        st.exception(e)
        return False


def afficher_messages(messages):

    for message in messages:

        if isinstance(message, HumanMessage):
            with st.chat_message("user"):
                st.markdown(message.content)

        elif isinstance(message, AIMessage):

            if isinstance(message.content, str) and message.content.strip():
                with st.chat_message("assistant"):
                    st.markdown(message.content)


def lancer_action_rapide(question):
    """Ouvre l'assistant et prépare une question rapide."""

    if not st.session_state.passager_valide:
        st.session_state.page = "dashboard"
        st.session_state.message_selection = (
            "Sélectionnez d'abord un passager valide pour utiliser l'assistant."
        )
        st.rerun()

    st.session_state.page = "assistant"
    st.session_state.question_en_attente = question
    st.rerun()


# ============================================================
# CONFIRMATION HITL
# ============================================================

def afficher_confirmation_hitl():

    confirmation = st.session_state.confirmation_en_attente

    if not confirmation:
        return

    type_confirmation = confirmation.get("type")

    # CHANGEMENT DE VOL

    if type_confirmation == "confirmation_modification":

        st.subheader("✈️ Confirmation de simulation de changement")

        st.write(
            confirmation.get(
                "message",
                "Voulez-vous confirmer cette simulation de changement ?"
            )
        )

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Billet concerné :**")
            st.write(confirmation.get("billet_id", "Non indiqué"))

        with col2:
            st.write("**Nouveau vol :**")
            st.write(
                confirmation.get("nouveau_vol")
                or confirmation.get("nouveau_numero_vol")
                or "Non indiqué"
            )

        frais = confirmation.get(
            "total_a_payer",
            confirmation.get("frais")
        )

        if frais is not None:
            st.metric("Coût total estimé", f"{frais} DT")

        st.info(
            "Cette opération est une simulation uniquement. "
            "Aucun billet ne sera modifié et aucun paiement ne sera effectué."
        )

        col_oui, col_non = st.columns(2)

        with col_oui:
            if st.button(
                "✅ Confirmer",
                type="primary",
                use_container_width=True,
                key="confirmer_modification"
            ):
                if reprendre_apres_confirmation("oui"):
                    st.rerun()

        with col_non:
            if st.button(
                "❌ Refuser",
                use_container_width=True,
                key="refuser_modification"
            ):
                if reprendre_apres_confirmation("non"):
                    st.rerun()

    # ANNULATION

    elif type_confirmation == "confirmation_annulation":

        st.subheader("❌ Confirmation de simulation d'annulation")

        st.write(
            confirmation.get(
                "message",
                "Voulez-vous confirmer cette simulation d'annulation ?"
            )
        )

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Billet concerné :**")
            st.write(confirmation.get("billet_id", "Non indiqué"))

        with col2:
            st.write("**Vol concerné :**")
            st.write(
                confirmation.get("numero_vol")
                or confirmation.get("vol")
                or "Non indiqué"
            )

        montant = confirmation.get("montant_remboursable")

        if montant is not None:
            st.metric(
                "Montant remboursable estimé",
                f"{montant} DT"
            )

        st.warning(
            "Attention : cette opération est une simulation uniquement. "
            "Aucun billet ne sera réellement annulé et aucun remboursement "
            "ne sera effectué."
        )

        st.write("**Souhaitez-vous confirmer cette simulation ?**")

        col_oui, col_non = st.columns(2)

        with col_oui:
            if st.button(
                "✅ Confirmer l'annulation",
                type="primary",
                use_container_width=True,
                key="confirmer_annulation"
            ):
                if reprendre_apres_confirmation("oui"):
                    st.rerun()

        with col_non:
            if st.button(
                "❌ Refuser",
                use_container_width=True,
                key="refuser_annulation"
            ):
                if reprendre_apres_confirmation("non"):
                    st.rerun()

    else:
        st.warning(
            "Une validation humaine est en attente, "
            "mais son type n'est pas reconnu."
        )
        st.json(confirmation)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    # LOGO

    st.markdown(
        """
        <div style="text-align:center; padding:10px 0 18px;">
            <div style="font-size:42px;">✈️</div>
            <h2 style="color:white; margin:5px 0;">CARTHAGE AIR</h2>
            <p style="color:#b8c9dc; font-size:11px;">
                VOTRE ASSISTANT DE VOYAGE INTELLIGENT
            </p>
            <span style="
                background:#174f3a;
                color:#8ef0b1;
                padding:5px 12px;
                border-radius:20px;
                font-size:11px;">
                ● Assistant disponible
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # CLIENT CONNECTÉ

    st.markdown("### 👤 CLIENT CONNECTÉ")

    if st.session_state.passager_valide:

        client = charger_dashboard(
            st.session_state.passager_dashboard,
            db_path=BASE
        )

        if client:

            p = client["passager"]

            initials = (
                str(p["prenom"])[0] + str(p["nom"])[0]
            ).upper()

            st.markdown(
                f"""
                <div style="
                    background:rgba(255,255,255,0.10);
                    border:1px solid rgba(255,255,255,0.20);
                    border-radius:14px;
                    padding:14px;
                    margin-bottom:15px;
                ">
                    <div style="
                        display:flex;
                        align-items:center;
                        gap:12px;
                    ">
                        <div style="
                            background:#c8102e;
                            color:white;
                            width:45px;
                            height:45px;
                            border-radius:50%;
                            display:flex;
                            align-items:center;
                            justify-content:center;
                            font-weight:bold;
                            font-size:17px;
                        ">
                            {html.escape(initials)}
                        </div>
                        <div>
                            <div style="color:white;font-weight:700;">
                                {html.escape(str(p['prenom']))}
                                {html.escape(str(p['nom']))}
                            </div>
                            <div style="color:#b8c9dc;font-size:12px;">
                                {html.escape(str(p['id']))}
                            </div>
                            <div style="color:#8ef0b1;font-size:11px;">
                                ● Client sélectionné
                            </div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            st.caption("Client introuvable.")

    else:
        st.caption("Aucun client sélectionné.")

    # LISTE DES CLIENTS AVEC SCROLL

    st.divider()
    st.markdown("### 👥 LISTE DES CLIENTS")

    clients = lister_passagers()

    recherche_client = st.text_input(
        "Rechercher un client",
        placeholder="Nom ou identifiant...",
        key="recherche_client_sidebar"
    )

    recherche = recherche_client.strip().lower()

    clients_filtres = [
        c for c in clients
        if recherche in (
            str(c["id"]) + " " +
            str(c["prenom"]) + " " +
            str(c["nom"])
        ).lower()
    ]

    if clients_filtres:

        # Zone défilante : hauteur maximale de 300 pixels

        with st.container(height=300, border=False):

            for client in clients_filtres:

                client_id = str(client["id"])

                est_actif = (
                    client_id == st.session_state.passager_dashboard
                    and st.session_state.passager_valide
                )

                libelle = (
                    f"🔴 {client['prenom']} {client['nom']}"
                    if est_actif
                    else f"👤 {client['prenom']} {client['nom']}"
                )

                if st.button(
                    libelle,
                    key=f"client_{client_id}",
                    use_container_width=True
                ):

                    if client_id != st.session_state.passager_dashboard:

                        st.session_state.messages = []
                        st.session_state.thread_id = str(uuid.uuid4())
                        st.session_state.question_en_attente = None
                        st.session_state.confirmation_en_attente = None

                    st.session_state.passager_dashboard = client_id
                    st.session_state.passager_valide = False
                    st.session_state.page = "dashboard"

                    st.rerun()

    else:
        st.caption("Aucun client trouvé.")

    # MENU PRINCIPAL

    st.divider()
    st.markdown("### 🧭 MENU PRINCIPAL")

    if st.button(
        "📊 Tableau de bord passager",
        use_container_width=True,
        key="open_dashboard"
    ):
        st.session_state.page = "dashboard"
        st.rerun()

    if st.button(
        "🤖 Assistant IA",
        use_container_width=True,
        key="open_assistant"
    ):
        st.session_state.page = "assistant"
        st.rerun()

    if st.button(
        "💬 Nouvelle conversation",
        use_container_width=True,
        key="new_chat"
    ):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.question_en_attente = None
        st.session_state.confirmation_en_attente = None
        st.session_state.page = "assistant"
        st.rerun()

    # ACCÈS RAPIDE

    st.divider()
    st.markdown("### ⚡ ACCÈS RAPIDE")
    st.caption("Choisissez une action pour commencer.")

    if st.button(
        "✈️ Consulter mes vols",
        use_container_width=True,
        key="quick_flights"
    ):
        lancer_action_rapide(
            "Je souhaite consulter mes prochains vols."
        )

    if st.button(
        "🔎 Rechercher un vol",
        use_container_width=True,
        key="quick_search"
    ):
        lancer_action_rapide(
            "Je souhaite rechercher un vol de Tunis à Paris. Quels vols sont disponibles ?"
        )

    if st.button(
        "🧳 Politique des bagages",
        use_container_width=True,
        key="quick_baggage"
    ):
        lancer_action_rapide(
            "Quelle est la politique de Carthage Air concernant les bagages ?"
        )

    if st.button(
        "🌤️ Consulter la météo",
        use_container_width=True,
        key="quick_weather"
    ):
        lancer_action_rapide(
            "Quelle est la météo à ma destination ?"
        )

    # INFORMATIONS

    st.divider()

    with st.expander("ℹ️ À propos de Carthage Air"):
        st.write(
            "Carthage Air est un assistant virtuel intelligent qui accompagne "
            "les passagers pour leurs demandes concernant les vols, les billets, "
            "la météo et les politiques."
        )

    with st.expander("🤖 Technologies utilisées"):
        st.markdown(
            """
            - **Groq** : modèle de langage
            - **LangGraph** : orchestration de l'agent
            - **RAG / ChromaDB** : recherche documentaire
            - **SQLite** : données des vols et billets
            - **LangSmith** : traçage et évaluation
            - **Streamlit** : interface utilisateur
            """
        )

    with st.expander("💡 Exemples de questions"):
        st.markdown(
            """
            - Quels sont mes prochains vols ?
            - Quels vols sont disponibles ?
            - Quels sont les frais pour un changement de billet ?
            - Quels sont les frais de modification ?
            - Quelle est la politique des bagages ?
            - Quelle est la météo à ma destination ?
            """
        )

    # FOOTER

    st.markdown(
        """
        <div style="
            text-align:center;
            color:#aabbd0;
            font-size:11px;
            padding-top:18px;
        ">
            <hr style="border-color:#52647a;">
            Carthage Air · Version 1.0<br>
            Powered by Artificial Intelligence
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# DASHBOARD PASSAGER
# ============================================================

if st.session_state.page == "dashboard":

    st.markdown(
        """
        <div class="hero">
            <h1>📊 Tableau de bord passager</h1>
            <p>
                Retrouvez vos informations personnelles,
                vos statistiques et vos prochains voyages.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.session_state.message_selection:
        st.info(st.session_state.message_selection)

    col_input, col_button = st.columns([3, 1])

    with col_input:

        passager_id_saisi = st.text_input(
            "Identifiant du passager",
            value=st.session_state.passager_dashboard,
            placeholder="Exemple : P1001"
        ).strip().upper()

    with col_button:

        st.write("")
        st.write("")

        rechercher = st.button(
            "🔎 Afficher",
            type="primary",
            use_container_width=True
        )

    if rechercher:

        ancien_identifiant = st.session_state.passager_dashboard

        if passager_id_saisi != ancien_identifiant:

            st.session_state.messages = []
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.question_en_attente = None
            st.session_state.confirmation_en_attente = None

        st.session_state.passager_dashboard = passager_id_saisi
        st.session_state.passager_valide = False

    identifiant = st.session_state.passager_dashboard

    if not identifiant:

        st.info(
            "Saisissez l'identifiant d'un passager, par exemple P1001, "
            "puis cliquez sur Afficher."
        )

    else:

        try:
            donnees = charger_dashboard(
                identifiant,
                db_path=BASE
            )

        except Exception as e:

            donnees = None
            st.error(
                f"Erreur lors de la lecture de la base de données : {e}"
            )

        if donnees is None:

            st.session_state.passager_valide = False
            st.error("Aucun passager trouvé avec cet identifiant.")

        else:

            st.session_state.passager_valide = True
            st.session_state.message_selection = ""

            passager = donnees["passager"]

            st.markdown(
                f"""
                <div class="carte">
                    <h3>👤 Bonjour {html.escape(str(passager['prenom']))}
                    {html.escape(str(passager['nom']))} !</h3>
                    <p>Identifiant : {html.escape(str(passager['id']))}</p>
                    <p>📧 {html.escape(str(passager['email'] or 'Non renseigné'))}</p>
                    <p>📞 {html.escape(str(passager['telephone'] or 'Non renseigné'))}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            # STATISTIQUES

            st.subheader("📈 Vue d'ensemble")

            c1, c2, c3 = st.columns(3)
            c4, c5, c6 = st.columns(3)

            c1.metric("🎫 Total billets", donnees["total_billets"])
            c2.metric("✅ Billets confirmés", donnees["billets_confirmes"])
            c3.metric("✈️ Prochains vols", donnees["prochains_vols"])
            c4.metric("🕘 Vols terminés", donnees["vols_termines"])
            c5.metric("❌ Vols annulés", donnees["vols_annules"])
            c6.metric("🌍 Destinations visitées", donnees["destinations_visitees"])

            # PROCHAINS VOYAGES

            st.divider()
            st.subheader("✈️ Mes prochains voyages")

            prochains = donnees["liste_prochains_vols"]

            if prochains:

                for vol in prochains:

                    with st.container(border=True):

                        col1, col2 = st.columns([3, 1])

                        with col1:

                            st.markdown(f"### {vol['numero']}")

                            st.markdown(
                                f"**{vol['ville_origine']}** "
                                f"→ **{vol['ville_destination']}**"
                            )

                            st.caption(
                                f"📅 {vol['date_depart']} "
                                f"· 🕒 {vol['heure_depart']} "
                                f"→ {vol['heure_arrivee']}"
                            )

                        with col2:

                            statut = vol["statut_vol"]

                            if statut == "prévu":
                                st.success("Prévu")

                            elif statut == "retardé":
                                st.warning("Retardé")

                            else:
                                st.info(statut)

                            st.caption(f"Billet : {vol['billet_id']}")
                            st.caption(
                                f"Siège : {vol['siege'] or 'Non attribué'}"
                            )

            else:

                st.info("Vous n'avez aucun prochain vol confirmé.")

            # HISTORIQUE

            st.divider()

            with st.expander("📚 Historique de mes billets"):

                historique = donnees["historique"]

                if historique:

                    lignes = []

                    for billet in historique:

                        lignes.append({
                            "Billet": billet["billet_id"],
                            "Vol": billet["numero"],
                            "Départ": billet["ville_origine"],
                            "Destination": billet["ville_destination"],
                            "Date": billet["date_depart"],
                            "Heure": billet["heure_depart"],
                            "Statut billet": billet["statut_billet"],
                            "Statut vol": billet["statut_vol"],
                            "Prix (DT)": billet["prix_paye"]
                        })

                    st.dataframe(
                        lignes,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info("Aucun billet dans votre historique.")

            st.divider()

            st.info(
                "💡 Besoin d'aide ? Cliquez sur Assistant IA dans la sidebar "
                "pour consulter vos vols, rechercher un vol, connaître les politiques "
                "ou calculer les frais d'un changement éventuel."
            )

    if st.button("💬 Retour à l'Assistant IA"):

        st.session_state.page = "assistant"
        st.rerun()

    st.stop()


# ============================================================
# ASSISTANT IA
# ============================================================

st.markdown(
    """
    <div class="hero">
        <h1>✈️ Assistant virtuel Carthage Air</h1>
        <p>
            Bonjour ! Je suis votre assistant virtuel Carthage Air.
            Comment puis-je vous aider aujourd'hui ?
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

if not st.session_state.passager_valide:

    st.warning(
        "Pour commencer, ouvrez le tableau de bord passager, saisissez un "
        "identifiant valide (par exemple P1001), puis cliquez sur Afficher."
    )


# AFFICHER L'HISTORIQUE

afficher_messages(st.session_state.messages)

# AFFICHER LES CONFIRMATIONS HITL

afficher_confirmation_hitl()

# ZONE DE SAISIE

question = st.chat_input(
    "Posez votre question ici...",
    disabled=(
        not st.session_state.passager_valide
        or st.session_state.confirmation_en_attente is not None
    )
)

if not question and st.session_state.question_en_attente:

    question = st.session_state.question_en_attente
    st.session_state.question_en_attente = None

if question and st.session_state.passager_valide:

    if envoyer_question(question):
        st.rerun()
