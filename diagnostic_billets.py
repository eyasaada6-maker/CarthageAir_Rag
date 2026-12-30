
import sqlite3
import os
from pathlib import Path

base = Path(os.environ["CARTHAGE_DB"])

print("Base utilisée :", base)
print("Base existe :", base.exists())

conn = sqlite3.connect(base)

requete = """
SELECT
    b.id,
    b.passager_id,
    b.famille,
    b.prix_paye,
    b.statut,
    v.numero,
    v.date_depart,
    v.heure_depart
FROM billets b
JOIN vols v ON b.vol_id = v.id
WHERE b.statut = 'confirmé'
AND v.date_depart >= '2026-12-16'
ORDER BY v.date_depart
"""

resultats = conn.execute(requete).fetchall()

print("\nNombre de billets futurs :", len(resultats))

for billet in resultats:
    print(billet)

conn.close()
