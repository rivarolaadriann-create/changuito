"""Convierte las filas extraídas de SEPA (extraer_region.py) en el JSON que usa la app.

Uso: python3 armar_datos.py cordoba.csv ../web/data/precios.json [min_cadenas]
Precio por tienda = mediana del precio de lista entre sus sucursales de la región.
Oferta de góndola = precio_promo1 vigente, con la cantidad mínima si dice "Llevando N unidades".
"""
import csv, json, re, statistics, sys, collections, datetime

# bandera SEPA -> (id de tienda, nombre visible, grupo para promos bancarias)
TIENDAS = {
    "Hipermercado Carrefour": ("carrefour_hiper", "Carrefour Hiper", "carrefour"),
    "Market": ("carrefour_market", "Carrefour Market", "carrefour"),
    "Express": ("carrefour_express", "Carrefour Express", "carrefour"),
    "Maxi": ("maxi", "Maxi Carrefour (mayorista)", "maxi"),
    "Disco": ("disco", "Disco", "disco"),
    "Vea": ("vea", "Vea", "vea"),
    "Jumbo": ("jumbo", "Jumbo", "jumbo"),
    "Changomas": ("changomas", "ChangoMás", "changomas"),
    "HiperChangomas": ("hiperchangomas", "HiperChangoMás", "changomas"),
    "La Anonima": ("laanonima", "La Anónima", "laanonima"),
    "Mariano Max": ("marianomax", "Mariano Max (mayorista)", "marianomax"),
}

def f(s):
    try:
        v = float(s)
        return v if v > 0 else None
    except (TypeError, ValueError):
        return None

def coord(s):
    """Latitud o longitud: en Argentina son negativas, así que no sirve f()."""
    try:
        v = round(float(s), 5)
        return v if v else None
    except (TypeError, ValueError):
        return None

def main():
    src, out = sys.argv[1], sys.argv[2]
    min_cad = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    hoy = datetime.date.today()
    lista = collections.defaultdict(lambda: collections.defaultdict(list))
    ofertas = collections.defaultdict(dict)
    descs = collections.defaultdict(collections.Counter)
    sucs = collections.defaultdict(dict)
    fecha = None
    for r in csv.DictReader(open(src, encoding="utf-8")):
        t = TIENDAS.get(r["bandera"])
        if not t:
            continue
        sid = t[0]; fecha = r["fecha"]
        sucs[sid][r["id_sucursal"]] = {"n": r["sucursal"], "dir": r["direccion"], "lat": coord(r["lat"]), "lon": coord(r["lon"])}
        p = f(r["precio_lista"])
        if not p:
            continue
        e = r["ean"]
        lista[e][sid].append(p)
        descs[e][(r["descripcion"], r["marca"])] += 1
        pr, ley = f(r["precio_promo1"]), r["promo1"].strip()
        if pr and pr < p and ley:
            m = re.search(r"hasta(?: el)? (\d\d)/(\d\d)/(\d{4})", ley, re.I)
            if m and datetime.date(int(m[3]), int(m[2]), int(m[1])) < hoy:
                continue
            n = re.search(r"Llevando (\d+)", ley)
            corto = re.split(r" - Vigencia| - Stock", ley)[0]
            if m:
                corto += f" (hasta {m[1]}/{m[2]})"
            prev = ofertas[e].get(sid)
            if not prev or pr / p < prev[0] / prev[3]:
                ofertas[e][sid] = [round(pr, 2), int(n[1]) if n else 1, corto[:90], p]
    prods = []
    for e, por in lista.items():
        if len(por) < min_cad:
            continue
        (d, m), _ = descs[e].most_common(1)[0]
        item = {"e": e, "d": d, "m": m, "p": {s: round(statistics.median(v), 2) for s, v in por.items()}}
        of = {s: o[:3] for s, o in ofertas.get(e, {}).items()}
        if of:
            item["o"] = of
        prods.append(item)
    prods.sort(key=lambda x: (-len(x["p"]), x["d"]))
    data = {
        "fecha": fecha, "region": "Córdoba Capital", "fuente": "SEPA, Secretaría de Comercio de la Nación (CC BY 4.0)",
        "tiendas": [{"id": t[0], "nombre": t[1], "grupo": t[2], "sucursales": list(sucs[t[0]].values())}
                    for t in TIENDAS.values() if sucs.get(t[0])],
        "productos": prods,
    }
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(out, "productos:", len(prods), "tiendas:", len(data["tiendas"]), file=sys.stderr)

if __name__ == "__main__":
    main()
