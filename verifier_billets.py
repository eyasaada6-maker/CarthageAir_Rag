
import sqlite3

con = sqlite3.connect("data/carthage_air.sqlite")
con = sqlite3.connect("data/carthage_air.sqlite")
con.row_factory = sqlite3.Row
print("Total billets :", con.execute(
    "SELECT COUNT(*) FROM billets"
).fetchone()[0])

print("Billets confirmés :", con.execute(
    "SELECT COUNT(*) FROM billets WHERE statut = 'confirmé'"
).fetchone()[0])

print("Billets confirmés futurs :", con.execute("""
    SELECT COUNT(*)
    FROM billets b
    JOIN vols v ON b.vol_id = v.id
    WHERE b.statut = 'confirmé'
    AND v.date_depart >= '2026-11-30'
""").fetchone()[0])

print("\n=== DATES DES BILLETS ===")

rows = con.execute("""
    SELECT v.date_depart, COUNT(*)
    FROM billets b
    JOIN vols v ON b.vol_id = v.id
    GROUP BY v.date_depart
    ORDER BY v.date_depart DESC
    LIMIT 10
""").fetchall()

for row in rows:
    print(row)




print("\n=== BILLETS CONFIRMÉS FUTURS ===")

rows = con.execute("""
    SELECT
        b.id AS billet_id,
        b.passager_id,
        b.famille,
        b.prix_paye,
        b.siege,
        v.id AS vol_id,
        v.numero,
        v.date_depart,
        v.heure_depart,
        a.ville AS origine,
        d.ville AS destination,
        v.places_restantes
    FROM billets b
    JOIN vols v ON b.vol_id = v.id
    JOIN aeroports a ON v.origine = a.code
    JOIN aeroports d ON v.destination = d.code
    WHERE b.statut = 'confirmé'
      AND v.date_depart >= '2026-11-30'
    ORDER BY v.date_depart, v.heure_depart
    LIMIT 20
""").fetchall()

for row in rows:
    print(dict(row))


con.close()
