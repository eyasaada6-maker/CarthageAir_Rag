
import sqlite3
import json
import os

from pathlib import Path
from datetime import date, datetime, timedelta

from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from langgraph.types import interrupt


# ============================================================
# CHEMIN DE LA BASE DE DONNEES
# ============================================================

RACINE = Path(__file__).resolve().parents[2]

CHEMIN_CONFIGURE = os.getenv("CARTHAGE_DB")

if CHEMIN_CONFIGURE:
    chemin = Path(CHEMIN_CONFIGURE)
    BASE = (
        chemin if chemin.is_absolute()
        else RACINE / chemin
    ).resolve()
else:
    BASE = RACINE / "data" / "carthage_air.sqlite"


# ============================================================
# CONNEXION SQLITE - LECTURE SEULE
# ============================================================

def connecter_db():
    """Ouvre la base SQLite en lecture seule."""

    if not BASE.exists():
        raise FileNotFoundError(
            f"Base de données introuvable : {BASE}"
        )

    uri = BASE.as_uri() + "?mode=ro"

    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# RECUPERER LE PASSAGER SELECTIONNE
# ============================================================

def obtenir_passager_selectionne(config: RunnableConfig) -> str:
    """
    Récupère l'identifiant du passager depuis la configuration
    LangGraph.
    """

    passager_id = (
        config.get("configurable", {}).get("passager_id")
    )

    if not passager_id or not isinstance(passager_id, str):
        raise ValueError(
            "Aucun passager n'est sélectionné. "
            "Veuillez sélectionner un passager dans le tableau de bord."
        )

    return passager_id


# ============================================================
# 1. CONSULTER LES VOLS DU PASSAGER SELECTIONNE
# ============================================================

@tool
def consulter_mes_vols(config: RunnableConfig) -> str:
    """
    Consulte les billets confirmés du passager sélectionné.
    """

    passager_id = obtenir_passager_selectionne(config)

    con = connecter_db()

    try:
        cursor = con.execute(
            """
            SELECT
                b.id AS billet_id,
                b.famille,
                b.siege,
                b.prix_paye,
                v.numero,
                v.date_depart,
                v.heure_depart,
                v.heure_arrivee,
                ao.ville AS origine,
                ad.ville AS destination,
                v.statut AS statut_vol,
                v.retard_minutes
            FROM billets b
            JOIN vols v ON b.vol_id = v.id
            JOIN aeroports ao ON v.origine = ao.code
            JOIN aeroports ad ON v.destination = ad.code
            WHERE b.passager_id = ?
              AND b.statut = 'confirmé'
            ORDER BY v.date_depart, v.heure_depart
            """,
            (passager_id,)
        )

        resultats = [
            dict(row) for row in cursor.fetchall()
        ]

        if not resultats:
            return (
                "Aucun billet confirmé trouvé "
                "pour le passager sélectionné."
            )

        return json.dumps(
            resultats,
            ensure_ascii=False
        )

    finally:
        con.close()


# ============================================================
# 2. RECHERCHER LES VOLS DISPONIBLES
# ============================================================

@tool
def rechercher_vols(
    ville_origine: str,
    ville_destination: str,
    date_depart: str
) -> str:
    """
    Recherche les vols disponibles entre deux villes
    pour une date au format YYYY-MM-DD.
    """

    if not ville_origine or not ville_destination or not date_depart:
        return (
            "L'origine, la destination et la date sont obligatoires."
        )

    try:
        date.fromisoformat(date_depart)

    except ValueError:
        return "Date invalide. Utilisez le format YYYY-MM-DD."

    con = connecter_db()

    try:
        cursor = con.execute(
            """
            SELECT
                v.numero,
                v.date_depart,
                v.heure_depart,
                v.heure_arrivee,
                ao.ville AS origine,
                ao.code AS aeroport_origine,
                ad.ville AS destination,
                ad.code AS aeroport_destination,
                v.statut,
                v.places_restantes,
                v.prix_light,
                v.prix_classic,
                v.prix_flex,
                v.prix_business
            FROM vols v
            JOIN aeroports ao ON v.origine = ao.code
            JOIN aeroports ad ON v.destination = ad.code
            WHERE LOWER(ao.ville) = LOWER(?)
              AND LOWER(ad.ville) = LOWER(?)
              AND v.date_depart = ?
              AND v.statut IN ('prévu', 'retardé')
              AND v.places_restantes > 0
            ORDER BY v.heure_depart
            LIMIT 20
            """,
            (
                ville_origine.strip(),
                ville_destination.strip(),
                date_depart
            )
        )

        resultats = [
            dict(row) for row in cursor.fetchall()
        ]

        if not resultats:
            return (
                f"Aucun vol disponible entre {ville_origine} "
                f"et {ville_destination} le {date_depart}."
            )

        return json.dumps(
            resultats,
            ensure_ascii=False
        )

    finally:
        con.close()


# ============================================================
# 3. CALCULER LES FRAIS HYPOTHETIQUES DE CHANGEMENT
# ============================================================

@tool
def calculer_frais_depuis_bdd(
    billet_id: str,
    nouveau_numero_vol: str,
    date_nouveau_vol: str,
    config: RunnableConfig
) -> dict:
    """
    Calcule les frais hypothétiques d'un changement de vol.
    Ne modifie jamais le billet ni la base de données.
    """

    passager_id = obtenir_passager_selectionne(config)

    if not billet_id or not nouveau_numero_vol or not date_nouveau_vol:
        return {
            "erreur": (
                "Le numéro du billet, le nouveau vol "
                "et sa date sont obligatoires."
            )
        }

    try:
        date.fromisoformat(date_nouveau_vol)

    except ValueError:
        return {
            "erreur": "Date invalide. Utilisez le format YYYY-MM-DD."
        }

    con = connecter_db()

    try:
        # 1. Récupérer le billet du passager

        billet = con.execute(
            """
            SELECT
                b.id AS billet_id,
                b.passager_id,
                b.famille,
                b.prix_paye,
                b.statut AS statut_billet,
                v.numero AS ancien_vol,
                v.heure_depart AS heure_ancien_vol,
                v.date_depart AS date_ancien_vol,
                v.statut AS statut_ancien_vol,
                v.origine,
                v.destination,
                ao.ville AS ville_origine,
                ad.ville AS ville_destination
            FROM billets b
            JOIN vols v ON b.vol_id = v.id
            JOIN aeroports ao ON v.origine = ao.code
            JOIN aeroports ad ON v.destination = ad.code
            WHERE b.id = ?
              AND b.passager_id = ?
              AND b.statut = 'confirmé'
            """,
            (billet_id, passager_id)
        ).fetchone()

        if billet is None:
            return {
                "erreur": (
                    "Billet introuvable ou non confirmé "
                    "pour le passager sélectionné."
                )
            }

        # 2. Vérifier la limite des 3 heures

        depart_initial = datetime.fromisoformat(
            f"{billet['date_ancien_vol']}T"
            f"{billet['heure_ancien_vol']}"
        )

        limite_modification = (
            depart_initial - timedelta(hours=3)
        )

        if datetime.now() >= limite_modification:
            return {
                "erreur": (
                    "Modification impossible : elle doit être demandée "
                    "au moins 3 heures avant le départ du vol."
                )
            }

        # 3. Vérifier le nouveau vol et le même trajet

        nouveau_vol = con.execute(
            """
            SELECT
                v.numero,
                v.date_depart,
                v.heure_depart,
                v.heure_arrivee,
                v.statut,
                v.places_restantes,
                ao.ville AS ville_origine,
                ad.ville AS ville_destination,
                ao.code AS aeroport_origine,
                ad.code AS aeroport_destination,
                v.prix_light,
                v.prix_classic,
                v.prix_flex,
                v.prix_business
            FROM vols v
            JOIN aeroports ao ON v.origine = ao.code
            JOIN aeroports ad ON v.destination = ad.code
            WHERE v.numero = ?
              AND v.date_depart = ?
              AND LOWER(ao.ville) = LOWER(?)
              AND LOWER(ad.ville) = LOWER(?)
              AND v.statut IN ('prévu', 'retardé')
              AND v.places_restantes > 0
            """,
            (
                nouveau_numero_vol.strip(),
                date_nouveau_vol,
                billet["ville_origine"],
                billet["ville_destination"]
            )
        ).fetchone()

        if nouveau_vol is None:
            return {
                "erreur": (
                    "Nouveau vol introuvable, indisponible "
                    "ou ne correspondant pas au trajet du billet."
                )
            }

        # 4. Frais fixes selon la famille tarifaire

        frais_fixes_par_famille = {
            "Light": 80,
            "Classic": 40,
            "Flex": 0,
            "Business": 0
        }

        colonnes_prix = {
            "Light": "prix_light",
            "Classic": "prix_classic",
            "Flex": "prix_flex",
            "Business": "prix_business"
        }

        famille = billet["famille"]

        if famille not in frais_fixes_par_famille:
            return {
                "erreur": "Famille tarifaire inconnue."
            }

        prix_paye = billet["prix_paye"]
        nouveau_prix = nouveau_vol[colonnes_prix[famille]]

        if prix_paye is None or nouveau_prix is None:
            return {
                "erreur": (
                    "Prix du billet ou du nouveau vol indisponible."
                )
            }

        # 5. Calcul du coût hypothétique

        frais_fixes = frais_fixes_par_famille[famille]

        difference_tarifaire = max(
            0,
            nouveau_prix - prix_paye
        )

        total = frais_fixes + difference_tarifaire

        return {
            "billet_id": billet["billet_id"],
            "ancien_vol": billet["ancien_vol"],
            "date_ancien_vol": billet["date_ancien_vol"],
            "nouveau_vol": nouveau_vol["numero"],
            "date_nouveau_vol": nouveau_vol["date_depart"],
            "heure_depart": nouveau_vol["heure_depart"],
            "heure_arrivee": nouveau_vol["heure_arrivee"],
            "aeroport_origine": nouveau_vol["aeroport_origine"],
            "aeroport_destination": nouveau_vol["aeroport_destination"],
            "famille": famille,
            "prix_paye": prix_paye,
            "nouveau_prix": nouveau_prix,
            "frais_fixes": frais_fixes,
            "difference_tarifaire": difference_tarifaire,
            "total_a_payer": total,
            "simulation_uniquement": True,
            "message": (
                "Estimation uniquement : aucun billet n'a été modifié "
                "et aucune réservation n'a été effectuée."
            )
        }

    finally:
        con.close()


# ============================================================
# 4. CALCULER LE REMBOURSEMENT HYPOTHETIQUE D'UNE ANNULATION
# ============================================================

@tool
def calculer_remboursement_depuis_bdd(
    billet_id: str,
    config: RunnableConfig
) -> dict:
    """
    Calcule le remboursement hypothétique d'un billet.
    Ne modifie jamais le billet ni la base de données.
    """

    passager_id = obtenir_passager_selectionne(config)

    if not billet_id:
        return {
            "erreur": "Le numéro du billet est obligatoire."
        }

    con = connecter_db()

    try:
        # 1. Vérifier que le billet appartient au passager

        billet = con.execute(
            """
            SELECT
                b.id AS billet_id,
                b.passager_id,
                b.famille,
                b.prix_paye,
                b.statut AS statut_billet,
                v.numero AS numero_vol,
                v.date_depart,
                v.heure_depart,
                v.statut AS statut_vol
            FROM billets b
            JOIN vols v ON b.vol_id = v.id
            WHERE b.id = ?
              AND b.passager_id = ?
            """,
            (billet_id.strip(), passager_id)
        ).fetchone()

        if billet is None:
            return {
                "erreur": (
                    "Billet introuvable pour le passager sélectionné."
                )
            }

        # 2. Vérifier le statut du billet

        if billet["statut_billet"] != "confirmé":
            return {
                "erreur": (
                    "Seuls les billets confirmés peuvent faire "
                    "l'objet d'une simulation d'annulation."
                )
            }

        # 3. Vérifier le prix

        prix_paye = billet["prix_paye"]

        if prix_paye is None:
            return {
                "erreur": "Le prix payé est indisponible."
            }

        # 4. Vérifier le délai minimum de 3 heures

        depart = datetime.fromisoformat(
            f"{billet['date_depart']}T"
            f"{billet['heure_depart']}"
        )

        limite_annulation = depart - timedelta(hours=3)

        if datetime.now() >= limite_annulation:
            return {
                "erreur": (
                    "Annulation impossible : la demande doit être "
                    "effectuée au moins 3 heures avant le départ."
                )
            }

        # 5. Calculer le remboursement selon la famille

        famille = billet["famille"]

        if famille == "Light":

            montant_remboursable = 0

            details = (
                "Billet Light non remboursable. "
                "Les éventuelles taxes aéroportuaires ne sont pas "
                "incluses, car elles ne sont pas enregistrées "
                "dans les données disponibles."
            )

            retenue = prix_paye

        elif famille == "Classic":

            retenue = 120

            montant_remboursable = max(
                0,
                prix_paye - retenue
            )

            details = (
                f"Prix payé : {prix_paye} DT. "
                f"Retenue : {retenue} DT."
            )

        elif famille in ("Flex", "Business"):

            retenue = 0
            montant_remboursable = prix_paye

            details = (
                "Remboursement intégral selon la politique tarifaire."
            )

        else:
            return {
                "erreur": "Famille tarifaire inconnue."
            }

        # 6. Retourner uniquement une simulation

        return {
            "billet_id": billet["billet_id"],
            "numero_vol": billet["numero_vol"],
            "date_depart": billet["date_depart"],
            "heure_depart": billet["heure_depart"],
            "famille": famille,
            "prix_paye": prix_paye,
            "retenue": retenue,
            "montant_remboursable": montant_remboursable,
            "devise": "DT",
            "details_remboursement": details,
            "simulation_uniquement": True,
            "message": (
                "Estimation uniquement : aucun billet n'a été annulé "
                "et aucun remboursement n'a été effectué."
            )
        }

    finally:
        con.close()


# ============================================================
# 5. DEMANDER LA CONFIRMATION HITL D'UN CHANGEMENT
# ============================================================

@tool
def demander_confirmation_modification(
    billet_id: str,
    nouveau_numero_vol: str,
    date_nouveau_vol: str,
    total_a_payer: int
) -> str:
    """
    Demande au passager de confirmer ou refuser
    une simulation de changement de vol.
    Aucun billet n'est modifié.
    """

    decision = interrupt({
        "type": "confirmation_modification",
        "message": (
            "Voulez-vous confirmer cette simulation de changement ?"
        ),
        "billet_id": billet_id,
        "nouveau_numero_vol": nouveau_numero_vol,
        "date_nouveau_vol": date_nouveau_vol,
        "total_a_payer": total_a_payer,
        "devise": "DT"
    })

    if (
        isinstance(decision, str)
        and decision.strip().lower() in ("oui", "confirmer")
    ):
        return (
            "Confirmation reçue. La simulation peut continuer. "
            "Aucun billet n'a été modifié et aucun paiement n'a été effectué."
        )

    return (
        "Simulation refusée par le passager. "
        "Le billet actuel reste inchangé."
    )


# ============================================================
# 6. DEMANDER LA CONFIRMATION HITL D'UNE ANNULATION
# ============================================================

@tool
def demander_confirmation_annulation(
    billet_id: str,
    numero_vol: str,
    montant_remboursable: int
) -> str:
    """
    Demande au passager de confirmer ou refuser
    une simulation d'annulation.
    Aucun billet n'est annulé.
    """

    decision = interrupt({
        "type": "confirmation_annulation",
        "message": (
            "Voulez-vous confirmer cette simulation d'annulation ?"
        ),
        "billet_id": billet_id,
        "numero_vol": numero_vol,
        "montant_remboursable": montant_remboursable,
        "devise": "DT"
    })

    if (
        isinstance(decision, str)
        and decision.strip().lower() in ("oui", "confirmer")
    ):
        return (
            "Confirmation reçue. La simulation d'annulation est confirmée. "
            "Aucun billet n'a été annulé et aucun remboursement "
            "n'a été effectué."
        )

    return (
        "Simulation d'annulation refusée par le passager. "
        "Le billet actuel reste inchangé."
    )


# ============================================================
# FONCTION DE DIAGNOSTIC EXISTANTE
# ============================================================

def verifier_billets_p1002():

    con = connecter_db()

    try:
        resultats = con.execute(
            """
            SELECT
                b.id AS billet_id,
                b.passager_id,
                b.statut AS statut_billet,
                b.famille,
                b.prix_paye,
                v.numero,
                v.date_depart,
                v.heure_depart,
                v.heure_arrivee,
                v.statut AS statut_vol
            FROM billets b
            JOIN vols v ON b.vol_id = v.id
            WHERE b.passager_id = 'P1002'
            """
        ).fetchall()

        for ligne in resultats:
            print(dict(ligne))

        if not resultats:
            print("Aucun billet trouvé pour P1002.")

    finally:
        con.close()


# ============================================================
# VERIFICATION DES OUTILS
# ============================================================

print("Chemin de la base :", BASE)
print("Base existe :", BASE.exists())

print("Outils Carthage Air chargés :")
print("- consulter_mes_vols")
print("- rechercher_vols")
print("- calculer_frais_depuis_bdd")
print("- demander_confirmation_modification")
print("- calculer_remboursement_depuis_bdd")
print("- demander_confirmation_annulation")
