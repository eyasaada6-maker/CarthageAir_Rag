
import sqlite3
from pathlib import Path
from datetime import date

from assistant_carthage_air.outils import connecter_db


# Chemin de la base SQLite originale (fallback)
DB_PATH = Path(__file__).resolve().parent / "data" / "carthage_air.sqlite"


def lister_passagers():
    """Récupère la liste des clients depuis la base active."""

    conn = connecter_db()

    try:
        passagers = conn.execute("""
            SELECT id, prenom, nom
            FROM passagers
            ORDER BY nom, prenom
        """).fetchall()

        return [dict(p) for p in passagers]

    finally:
        conn.close()


def charger_dashboard(passager_id, db_path=DB_PATH):
    """
    Récupère les informations et les statistiques
    d'un passager depuis la base SQLite.
    """

    passager_id = passager_id.strip().upper()

    if not passager_id:
        return None

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    try:
        # 1. Informations du passager
        passager = conn.execute("""
            SELECT id, prenom, nom, email, telephone
            FROM passagers
            WHERE id = ?
        """, (passager_id,)).fetchone()

        if not passager:
            return None

        aujourd_hui = date.today().isoformat()

        # 2. Récupération de tous les billets du passager
        billets = conn.execute("""
            SELECT
                b.id AS billet_id,
                b.famille,
                b.siege,
                b.prix_paye,
                b.statut AS statut_billet,
                v.numero,
                v.date_depart,
                v.heure_depart,
                v.heure_arrivee,
                v.origine,
                v.destination,
                v.statut AS statut_vol,
                v.retard_minutes,
                ao.ville AS ville_origine,
                ad.ville AS ville_destination
            FROM billets b
            JOIN vols v ON b.vol_id = v.id
            LEFT JOIN aeroports ao ON v.origine = ao.code
            LEFT JOIN aeroports ad ON v.destination = ad.code
            WHERE b.passager_id = ?
            ORDER BY v.date_depart DESC, v.heure_depart DESC
        """, (passager_id,)).fetchall()

        billets = [dict(b) for b in billets]

        # 3. Statistiques
        billets_confirmes = [
            b for b in billets
            if b["statut_billet"] == "confirmé"
        ]

        prochains_vols = [
            b for b in billets_confirmes
            if b["date_depart"] >= aujourd_hui
            and b["statut_vol"] in ("prévu", "retardé")
        ]

        vols_termines = [
            b for b in billets_confirmes
            if b["date_depart"] < aujourd_hui
        ]

        vols_annules = [
            b for b in billets
            if b["statut_vol"] == "annulé"
        ]

        destinations_visitees = {
            b["ville_destination"]
            for b in billets_confirmes
            if b["date_depart"] < aujourd_hui
            and b["ville_destination"]
        }

        # 4. Retour des données
        return {
            "passager": dict(passager),
            "total_billets": len(billets),
            "billets_confirmes": len(billets_confirmes),
            "prochains_vols": len(prochains_vols),
            "vols_termines": len(vols_termines),
            "vols_annules": len(vols_annules),
            "destinations_visitees": len(destinations_visitees),
            "liste_prochains_vols": sorted(
                prochains_vols,
                key=lambda b: (
                    b["date_depart"],
                    b["heure_depart"]
                )
            ),
            "historique": billets
        }

    finally:
        conn.close()
