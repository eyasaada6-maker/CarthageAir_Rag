
from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.tools import tool


# Chemins du projet
RACINE = Path(__file__).resolve().parent
CHEMIN_CHROMA = RACINE / "data" / "chroma_db"


# Charger le modèle d'embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)


# Charger la base vectorielle
vectorstore = Chroma(
    persist_directory=str(CHEMIN_CHROMA),
    embedding_function=embeddings,
    collection_name="politique_carthage_air"
)


# Créer un outil de recherche dans la politique
@tool
def rechercher_politique(question: str) -> str:
    """Recherche dans la politique officielle de Carthage Air les règles concernant les bagages, remboursements, modifications et retards."""

    documents = vectorstore.similarity_search(
        question,
        k=3
    )

    if not documents:
        return "Aucune information pertinente trouvée dans la politique."

    resultat = []

    for doc in documents:
        page = doc.metadata.get("page", "inconnue")
        resultat.append(
            f"Page {page + 1 if isinstance(page, int) else page} :\n"
            f"{doc.page_content}"
        )

    return "\n\n".join(resultat)


print("Outil RAG initialisé avec succès !")
