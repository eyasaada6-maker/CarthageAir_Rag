
import sqlite3

conn = sqlite3.connect("data/carthage_air.sqlite")
conn.row_factory = sqlite3.Row

sql = """
SELECT
    b.id AS billet,
    b.passager_id,
    v.numero AS vol_actuel,
    v.date_depart,
    a.ville AS origine,
    d.ville AS destination,
    alt.numero AS vol_alternatif,
    alt.heure_depart,
    alt.places_restantes
FROM billets b
JOIN vols v ON b.vol_id = v.id
JOIN aeroports a ON v.origine = a.code
JOIN aeroports d ON v.destination = d.code
JOIN vols alt
    ON alt.origine = v.origine
    AND alt.destination = v.destination
    AND alt.date_depart = v.date_depart
    AND alt.numero != v.numero
WHERE b.statut = 'confirmé'
  AND v.date_depart >= date('now')
  AND v.statut IN ('prévu', 'retardé')
  AND alt.statut IN ('prévu', 'retardé')
  AND alt.places_restantes > 0
  AND b.id != 'B000003'
LIMIT 10
"""

rows = conn.execute(sql).fetchall()

for row in rows:
    print(dict(row))

if not rows:
    print("Aucun scénario trouvé.")

conn.close()
