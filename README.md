# ✈️ Carthage Air – Assistant Virtuel Intelligent

## Présentation

**Carthage Air** est un assistant virtuel intelligent conçu pour accompagner les passagers dans la gestion et la consultation de leurs informations de voyage.

L'application utilise un agent conversationnel capable de comprendre les demandes formulées en langage naturel, d'interroger des outils spécialisés et de fournir des réponses contextualisées à partir de données fiables.

Le projet combine l'intelligence artificielle, le traitement du langage naturel, la recherche documentaire augmentée (RAG) et une base de données relationnelle.

## Objectifs du projet

- Centraliser les informations de voyage des passagers.
- Consulter les billets et les vols associés à un passager.
- Rechercher des vols selon différents critères.
- Répondre aux questions concernant les politiques tarifaires et les bagages.
- Consulter les conditions météorologiques à destination.
- Calculer les frais estimés de modification et les montants remboursables.
- Intégrer une validation humaine avant les simulations d'opérations sensibles.

## Fonctionnalités principales

### 1. Gestion des passagers et tableau de bord
- Sélection d'un passager.
- Consultation des informations personnelles disponibles.
- Affichage des statistiques et des billets.
- Visualisation des prochains voyages et de l'historique.

### 2. Assistant conversationnel intelligent
- Interaction en langage naturel.
- Compréhension des demandes des passagers.
- Utilisation dynamique d'outils métier.
- Gestion du contexte conversationnel avec LangGraph.

### 3. Recherche documentaire – RAG
- Recherche sémantique dans le document de politique de la compagnie.
- Consultation des conditions tarifaires.
- Réponses basées sur les passages documentaires pertinents.
- Utilisation de ChromaDB pour l'indexation vectorielle.

### 4. Service météorologique
- Consultation de la météo à destination.
- Prise en compte de la date et de l'heure d'arrivée.
- Utilisation d'Open-Meteo et de Nominatim.

### 5. Simulations avec validation humaine (HITL)
- Simulation de modification de billet.
- Calcul des frais estimés.
- Simulation d'annulation.
- Estimation des montants remboursables.
- Confirmation ou refus explicite par le passager.

**Remarque :** les opérations de modification et d'annulation sont uniquement simulées. Aucune réservation réelle, transaction, modification ou opération de remboursement n'est effectuée.

## Architecture technique

L'application repose sur une architecture organisée en plusieurs couches :

- **Interface utilisateur :** Streamlit.
- **Agent conversationnel :** LangGraph.
- **Modèle de langage :** GPT-OSS-20B via Groq.
- **Orchestration :** LangChain et LangGraph.
- **Base de données relationnelle :** SQLite.
- **Recherche documentaire :** RAG et ChromaDB.
- **Embeddings :** Sentence Transformers.
- **Service météorologique :** Open-Meteo.
- **Géocodage :** Nominatim.
- **Observabilité :** LangSmith.

## Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Langage principal |
| Streamlit | Interface web interactive |
| LangGraph | Orchestration de l'agent |
| LangChain | Intégration des outils et du modèle |
| Groq | Inférence du modèle de langage |
| SQLite | Gestion des données |
| ChromaDB | Base vectorielle |
| RAG | Recherche documentaire augmentée |
| Sentence Transformers | Génération des embeddings |
| Open-Meteo | Données météorologiques |
| Nominatim | Géocodage |
| LangSmith | Traçage et observabilité |
| uv | Gestion de l'environnement Python |

## Organisation du projet

```text
assistant-carthage-air/
│
├── src/
│   └── assistant_carthage_air/
│       ├── app.py
│       ├── graphe.py
│       ├── outils.py
│       ├── meteo.py
│       └── modele.py
│
├── data/
│   └── (bases de données locales)
│
├── dashboard.py
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env.example
└── README.md
```

*L'arborescence est indicative et peut être adaptée selon les fichiers présents dans la version publiée.*

## Installation et lancement

### Prérequis

- Python 3.12 ou supérieur.
- uv.
- Une clé API Groq.
- Git.

### 1. Cloner le dépôt

```bash
git clone https://github.com/VOTRE-USERNAME/assistant-carthage-air.git
cd assistant-carthage-air
```

### 2. Installer les dépendances

```bash
uv sync
```

### 3. Configurer les variables d'environnement

Créer un fichier `.env` à partir de `.env.example` et renseigner les clés nécessaires.

Ne jamais publier les clés API sur GitHub.

### 4. Lancer l'application

```bash
uv run streamlit run src/assistant_carthage_air/app.py
```

## Sécurité et confidentialité

Le projet intègre plusieurs mécanismes de protection :

- Isolation des conversations entre les passagers.
- Vérification de l'appartenance des billets au passager sélectionné.
- Rejet des identifiants de billets inexistants.
- Séparation entre la base originale et la base de test.
- Protection des opérations sensibles par validation humaine.
- Utilisation de variables d'environnement pour les secrets.

## Tests et validation

Les scénarios de test couvrent notamment :

- La consultation et la recherche des vols.
- Les calculs tarifaires.
- Les simulations de modification et d'annulation.
- Les confirmations et refus HITL.
- Le contrôle d'accès aux billets.
- La recherche documentaire RAG.
- La consultation météorologique.

## Perspectives d'amélioration

- Ajouter une authentification individuelle renforcée.
- Développer des tests automatisés.
- Améliorer l'évaluation de la pertinence du RAG.
- Renforcer l'observabilité et la gestion des erreurs.
- Améliorer l'expérience utilisateur et l'affichage mobile.

## Auteur

Projet académique : **Carthage Air – Assistant Virtuel Intelligent**

Développement réalisé dans le cadre d'un projet de conception et de réalisation d'un assistant conversationnel intelligent.

---

*Technologies : Python · Streamlit · LangGraph · Groq · SQLite · ChromaDB · RAG*
