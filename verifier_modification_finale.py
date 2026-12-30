
import sqlite3

conn = sqlite3.connect("data/carthage_air.sqlite")
conn.row_factory = sqlite3.Row

print("=== ETAT DU BILLET B000003 ===")

billet = conn.execute("""
    SELECT
        b.id,
        b.passager_id,
        b.statut,
        v.numero,
        v.date_depart,
        v.heure_depart
    FROM billets b
    JOIN vols v ON b.vol_id = v.id
    WHERE b.id = 'B000003'
""").fetchone()

print(dict(billet) if billet else "Billet introuvable")

print("\n=== DISPONIBILITE DES VOLS ===")

vols = conn.execute("""
    SELECT numero, date_depart, places_restantes
    FROM vols
    WHERE numero IN ('CT105', 'CT107')
      AND date_depart = '2026-11-30'
    ORDER BY numero
""").fetchall()

for vol in vols:
    print(dict(vol))

conn.close()
