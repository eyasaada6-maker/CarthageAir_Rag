
import sqlite3

con = sqlite3.connect("data/carthage_air.sqlite")
con.row_factory = sqlite3.Row

rows = con.execute("""
    SELECT
        v.id,
        v.numero,
        v.date_depart,
        v.heure_depart,
        v.heure_arrivee,
        v.statut,
        v.places_restantes,
        v.prix_classic,
        a.ville AS origine,
        d.ville AS destination
    FROM vols v
    JOIN aeroports a ON v.origine = a.code
    JOIN aeroports d ON v.destination = d.code
    WHERE LOWER(a.ville) = 'paris'
      AND LOWER(d.ville) = 'tunis'
      AND v.date_depart = '2026-11-30'
      AND v.numero != 'CT105'
      AND v.statut IN ('prévu', 'retardé')
      AND v.places_restantes > 0
    ORDER BY v.heure_depart
""").fetchall()

print("=== VOLS ALTERNATIFS PARIS → TUNIS ===")

for row in rows:
    print(dict(row))

con.close()

