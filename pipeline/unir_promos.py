"""Junta las promos leídas de MODO con las cargadas a mano y descarta las vencidas.

Uso: python3 unir_promos.py ../web/data/promos_modo.json promos_manual.json ../web/data/promos.json
"""
import datetime, json, sys

hoy = datetime.date.today().isoformat()
modo, manual = (json.load(open(a, encoding="utf-8")) for a in sys.argv[1:3])
out = sys.argv[3]
por_id = {}
for p in modo["promos"] + manual["promos"]:
    if p.get("hasta") and p["hasta"] < hoy:
        continue
    if not p.get("grupos") or not p.get("pct"):
        continue
    por_id[p["id"]] = p
json.dump({"actualizado": hoy, "promos": list(por_id.values())}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, len(por_id), "promos vigentes", file=sys.stderr)
