
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver


# 1. Définir les données de la modification
class EtatModification(TypedDict):
    vol_actuel: str
    nouveau_vol: str
    frais: float
    decision: str
    resultat: str


# 2. Demander la validation humaine
def validation_humaine(state: EtatModification):

    decision = interrupt({
        "message": "Confirmez-vous cette modification ?",
        "vol_actuel": state["vol_actuel"],
        "nouveau_vol": state["nouveau_vol"],
        "frais": state["frais"],
        "devise": "DT"
    })

    return {"decision": decision}


# 3. Traiter la décision
def traiter_decision(state: EtatModification):

    if state["decision"] == "oui":
        resultat = (
            "Modification confirmée par le passager. "
            "Simulation uniquement : aucun billet modifié."
        )
    else:
        resultat = (
            "Modification refusée par le passager. "
            "Le billet actuel reste inchangé."
        )

    return {"resultat": resultat}


# 4. Construire le graphe
workflow = StateGraph(EtatModification)

workflow.add_node("validation", validation_humaine)
workflow.add_node("traitement", traiter_decision)

workflow.add_edge(START, "validation")
workflow.add_edge("validation", "traitement")
workflow.add_edge("traitement", END)


# 5. Ajouter la mémoire
memoire = MemorySaver()

app_hitl = workflow.compile(checkpointer=memoire)


print("Graphe HITL Carthage Air créé avec succès !")
