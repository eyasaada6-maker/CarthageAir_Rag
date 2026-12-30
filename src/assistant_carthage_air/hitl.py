
from langchain_core.tools import tool
from langgraph.types import interrupt

from assistant_carthage_air.outils import (
    modifier_billet_transaction,
    ajouter_vol_transaction,
    modifier_vol_transaction,
    supprimer_vol_transaction
)


# ==========================================
# 1. MODIFICATION D'UN BILLET
# ==========================================

@tool
def demander_confirmation_modification(
    passager_id: str,
    billet_id: str,
    ancien_numero_vol: str,
    ancienne_date: str,
    nouveau_numero_vol: str,
    nouvelle_date: str,
    frais: float
) -> str:
    """
    Demande la confirmation du passager avant de modifier son billet.
    La transaction SQLite est exécutée uniquement après confirmation.
    """

    decision = interrupt({
        "type": "confirmation_modification",
        "message": "Voulez-vous confirmer cette modification de vol ?",
        "billet_id": billet_id,
        "vol_actuel": f"{ancien_numero_vol} ({ancienne_date})",
        "nouveau_vol": f"{nouveau_numero_vol} ({nouvelle_date})",
        "frais": frais,
        "devise": "DT"
    })

    if not isinstance(decision, str) or decision.strip().lower() != "oui":
        return (
            f"Demande de modification refusée. "
            f"Billet {billet_id} inchangé. "
            f"Le vol reste {ancien_numero_vol}."
        )

    try:
        resultat = modifier_billet_transaction(
            passager_id=passager_id,
            billet_id=billet_id,
            ancien_numero_vol=ancien_numero_vol,
            ancienne_date=ancienne_date,
            nouveau_numero_vol=nouveau_numero_vol,
            nouvelle_date=nouvelle_date
        )

        return (
            f"{resultat}\n"
            f"Frais de modification estimés : {frais} DT. "
            "Aucun paiement réel n'a été effectué."
        )

    except Exception as e:
        return (
            f"Échec de la modification du billet {billet_id} : {e}. "
            "Aucune modification n'a été enregistrée."
        )


# ==========================================
# 2. AJOUTER UN VOL AVEC CONFIRMATION
# ==========================================

@tool
def demander_confirmation_ajout_vol(
    numero: str,
    date_depart: str,
    heure_depart: str,
    heure_arrivee: str,
    origine: str,
    destination: str,
    capacite: int,
    places_restantes: int,
    prix_light: float,
    prix_classic: float,
    prix_flex: float,
    prix_business: float,
    statut: str = "prévu",
    retard_minutes: int = 0
) -> str:
    """
    Demande une confirmation avant l'ajout d'un vol.
    """

    decision = interrupt({
        "type": "confirmation_ajout_vol",
        "message": "Confirmez-vous l'ajout de ce vol ?",
        "vol": {
            "numero": numero,
            "date_depart": date_depart,
            "heure_depart": heure_depart,
            "heure_arrivee": heure_arrivee,
            "origine": origine,
            "destination": destination,
            "capacite": capacite,
            "places_restantes": places_restantes,
            "prix_light": prix_light,
            "prix_classic": prix_classic,
            "prix_flex": prix_flex,
            "prix_business": prix_business,
            "statut": statut,
            "retard_minutes": retard_minutes
        },
        "devise": "DT"
    })

    if not isinstance(decision, str) or decision.strip().lower() != "oui":
        return (
            "Ajout du vol refusé. "
            "Aucune donnée n'a été enregistrée."
        )

    try:
        resultat = ajouter_vol_transaction(
            numero=numero,
            date_depart=date_depart,
            heure_depart=heure_depart,
            heure_arrivee=heure_arrivee,
            origine=origine,
            destination=destination,
            capacite=capacite,
            places_restantes=places_restantes,
            prix_light=prix_light,
            prix_classic=prix_classic,
            prix_flex=prix_flex,
            prix_business=prix_business,
            statut=statut,
            retard_minutes=retard_minutes
        )

        return resultat

    except Exception as e:
        return (
            f"Échec de l'ajout du vol : {e}. "
            "Aucune donnée n'a été enregistrée."
        )


# ==========================================
# 3. MODIFIER UN VOL AVEC CONFIRMATION
# ==========================================

@tool
def demander_confirmation_modification_vol(
    vol_id: int,
    modifications: dict
) -> str:
    """
    Demande une confirmation avant de modifier un vol.
    modifications contient les champs à modifier et leurs nouvelles valeurs.
    """

    decision = interrupt({
        "type": "confirmation_modification_vol",
        "message": "Confirmez-vous la modification de ce vol ?",
        "vol_id": vol_id,
        "modifications": modifications
    })

    if not isinstance(decision, str) or decision.strip().lower() != "oui":
        return (
            f"Modification du vol ID {vol_id} refusée. "
            "Aucune donnée n'a été modifiée."
        )

    try:
        resultat = modifier_vol_transaction(
            vol_id=vol_id,
            modifications=modifications
        )

        return resultat

    except Exception as e:
        return (
            f"Échec de la modification du vol ID {vol_id} : {e}. "
            "Aucune modification n'a été enregistrée."
        )


# ==========================================
# 4. SUPPRIMER UN VOL AVEC CONFIRMATION
# ==========================================

@tool
def demander_confirmation_suppression_vol(
    vol_id: int,
    numero: str
) -> str:
    """
    Demande une confirmation avant de supprimer un vol.
    """

    decision = interrupt({
        "type": "confirmation_suppression_vol",
        "message": "Attention : confirmez-vous la suppression de ce vol ?",
        "vol_id": vol_id,
        "numero": numero
    })

    if not isinstance(decision, str) or decision.strip().lower() != "oui":
        return (
            f"Suppression du vol {numero} refusée. "
            "Le vol est conservé dans la base de données."
        )

    try:
        resultat = supprimer_vol_transaction(
            vol_id=vol_id
        )

        return resultat

    except Exception as e:
        return (
            f"Échec de la suppression du vol {numero} : {e}. "
            "Le vol n'a pas été supprimé."
        )


# ==========================================
# FIN DU FICHIER HITL.PY
# ==========================================

print("Outils HITL chargés avec succès !")
