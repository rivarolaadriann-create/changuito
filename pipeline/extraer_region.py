"""Extrae de un archivo diario de SEPA los precios de las sucursales cercanas a un punto.

Uso: python3 extraer_region.py sepa_viernes.zip salida.csv [lat lon radio_km]
Por defecto: Córdoba Capital (centro -31.4167, -64.1833), radio 12 km.
Fuente: SEPA, Secretaría de Comercio (licencia CC BY 4.0).
"""
import csv, io, math, sys, zipfile

def km(a, b, c, d):
    r = math.radians
    x = math.sin(r(c - a) / 2) ** 2 + math.cos(r(a)) * math.cos(r(c)) * math.sin(r(d - b) / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))

def leer(zf, nombre):
    n = next(x for x in zf.namelist() if x.endswith(nombre))
    f = io.TextIOWrapper(zf.open(n), encoding="utf-8-sig", errors="replace", newline="")
    for row in csv.DictReader(f, delimiter="|"):
        yield {k.strip(): (v or "").strip() for k, v in row.items() if k}

def num(s):
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None

def direccion(calle, numero):
    """Algunas cadenas ya ponen el número dentro de la calle: no repetirlo."""
    calle, numero = (calle or "").strip(), (numero or "").strip()
    return calle if not numero or calle.endswith(numero) else f"{calle} {numero}"


def main():
    src, out = sys.argv[1], sys.argv[2]
    lat, lon, rad = (float(x) for x in (sys.argv[3:6] or (-31.4167, -64.1833, 12)))
    cols = ["fecha", "comercio", "bandera", "id_sucursal", "sucursal", "direccion", "lat", "lon",
            "ean", "descripcion", "marca", "presentacion", "precio_lista", "precio_promo1", "promo1", "precio_promo2", "promo2"]
    n = 0
    with zipfile.ZipFile(src) as outer, open(out, "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo); w.writerow(cols)
        for name in sorted(outer.namelist()):
            if not name.endswith(".zip"):
                continue
            fecha = name.split("/")[0]
            zf = zipfile.ZipFile(io.BytesIO(outer.read(name)))
            try:
                banderas = {(r["id_comercio"], r["id_bandera"]): r["comercio_bandera_nombre"] for r in leer(zf, "comercio.csv")}
                sucs = {}
                for s in leer(zf, "sucursales.csv"):
                    la, lo = num(s.get("sucursales_latitud", "")), num(s.get("sucursales_longitud", ""))
                    if la is None or lo is None or km(lat, lon, la, lo) > rad:
                        continue
                    sucs[(s["id_comercio"], s["id_bandera"], s["id_sucursal"])] = s
                if not sucs:
                    continue
                for p in leer(zf, "productos.csv"):
                    key = (p.get("id_comercio"), p.get("id_bandera"), p.get("id_sucursal"))
                    s = sucs.get(key)
                    if not s:
                        continue
                    w.writerow([fecha, key[0], banderas.get(key[:2], key[1]), key[2], s["sucursales_nombre"],
                                direccion(s["sucursales_calle"], s["sucursales_numero"]), s["sucursales_latitud"], s["sucursales_longitud"],
                                p.get("id_producto", ""), p.get("productos_descripcion", ""), p.get("productos_marca", ""),
                                f'{p.get("productos_cantidad_presentacion", "")} {p.get("productos_unidad_medida_presentacion", "")}'.strip(),
                                p.get("productos_precio_lista", ""), p.get("productos_precio_unitario_promo1", ""), p.get("productos_leyenda_promo1", ""),
                                p.get("productos_precio_unitario_promo2", ""), p.get("productos_leyenda_promo2", "")])
                    n += 1
                print(name, "sucursales:", len(sucs), file=sys.stderr)
            except (StopIteration, KeyError) as e:
                print(name, "omitido:", e, file=sys.stderr)
    print("filas:", n, file=sys.stderr)

if __name__ == "__main__":
    main()
