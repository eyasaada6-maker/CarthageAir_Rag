
from langchain_core.tools import tool


@tool
def calculer_frais_modification(
    famille: str,
    prix_paye: float,
    nouveau_prix: float
) -> str:
    """
    Calcule les frais de modification d'un billet Carthage Air.
    Prend en compte la famille tarifaire et la différence de prix.
    """

    frais_fixes = {
        "Light": 80,
        "Classic": 40,
        "Flex": 0,
        "Business": 0
    }

    if famille not in frais_fixes:
        return "Famille tarifaire inconnue."

    if prix_paye < 0 or nouveau_prix < 0:
        return "Les prix doivent être positifs."

    frais = frais_fixes[famille]

    difference = max(0, nouveau_prix - prix_paye)

    total = frais + difference

    return (
        f"Famille : {famille}\n"
        f"Frais fixes : {frais} DT\n"
        f"Différence tarifaire : {difference} DT\n"
        f"Total à payer : {total} DT"
    )
