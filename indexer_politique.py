
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# 1. Définir les chemins
RACINE = Path(__file__).resolve().parent

CHEMIN_PDF = RACINE / "data" / "politique_carthage_air.pdf"
CHEMIN_CHROMA = RACINE / "data" / "chroma_db"


# 2. Vérifier que le PDF existe
if not CHEMIN_PDF.exists():
    raise FileNotFoundError(
        f"PDF introuvable : {CHEMIN_PDF}"
    )


# 3. Charger le document PDF
loader = PyPDFLoader(str(CHEMIN_PDF))
documents = loader.load()

print(f"Nombre de pages chargées : {len(documents)}")


# 4. Découper le document en petits morceaux
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split_documents(documents)

print(f"Nombre de chunks créés : {len(chunks)}")


# 5. Initialiser le modèle d'embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)


# 6. Créer la base vectorielle ChromaDB
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=str(CHEMIN_CHROMA),
    collection_name="politique_carthage_air"
)

print("Indexation terminée avec succès !")
print(f"Base vectorielle enregistrée dans : {CHEMIN_CHROMA}")
