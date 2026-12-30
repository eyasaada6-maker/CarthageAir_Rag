
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Charger les variables du fichier .env
racine = Path(__file__).resolve().parents[2]
load_dotenv(racine / ".env")

# Vérifier la présence de la clé API
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("La clé GROQ_API_KEY est absente du fichier .env")

# Initialiser le modèle Groq
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

print("Modèle Groq initialisé avec succès !")
