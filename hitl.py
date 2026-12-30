
from langgraph.types import interrupt


def demander_confirmation(
    numero_vol_actuel: str,
    numero_nouveau_vol: str,
    frais: float
):
    """
    Suspend l'exécution et demande une confirmation humaine.
    Aucune modification réelle du billet n'est effectuée.
    """

    decision = interrupt({
        "type": "confirmation_modification",
        "message": "Voulez-vous confirmer cette modification de vol ?",
        "vol_actuel": numero_vol_actuel,
        "nouveau_vol": numero_nouveau_vol,
        "frais": frais,
        "devise": "DT"
    })

    if decision == "oui":
        return {
            "statut": "confirme",
            "message": (
                "Votre demande de modification a été confirmée. "
                "Attention : aucune modification réelle du billet "
                "n'a été effectuée."
            )
        }

    return {
        "statut": "refuse",
        "message": (
            "Vous avez refusé la modification. "
            "Votre billet actuel reste inchangé."
        )
    }
