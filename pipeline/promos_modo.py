"""Lee las promos de supermercados publicadas por MODO y las pasa al formato de la app.

Uso: python3 promos_modo.py ../web/data/promos_modo.json
Lee https://www.modo.com.ar/promos (listado) y el detalle de cada promo de súper, y extrae
de sus bases y condiciones: porcentaje, tope, período del tope, compra mínima, días,
vigencia, bancos adheridos y forma de acreditación. Si una regla no se puede leer,
la promo queda marcada "revisar" para que la confirme una persona.
"""
import datetime, html, json, re, sys, time, urllib.request

BASE = "https://www.modo.com.ar"
UA = {"User-Agent": "Mozilla/5.0 (compatible; comparador-super/0.1)"}
# palabra en el nombre de la promo -> grupo de tiendas de la app
GRUPOS = {"vea": "vea", "disco": "disco", "jumbo": "jumbo", "anónima": "laanonima", "anonima": "laanonima",
          "changomás": "changomas", "changomas": "changomas", "carrefour": "carrefour", "dia": "dia",
          "cordiez": "cordiez", "libertad": "libertad", "mami": "mami", "coto": "coto"}
DIAS = {"LUNES": 0, "MARTES": 1, "MIERCOLES": 2, "MIÉRCOLES": 2, "JUEVES": 3, "VIERNES": 4, "SABADO": 5, "SÁBADO": 5, "DOMINGO": 6}
MESES = {m: i + 1 for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}
BANCOS = {"nación": "nacion", "galicia": "galicia", "santander": "santander", "bbva": "bbva", "macro": "macro", "icbc": "icbc",
          "ciudad": "ciudad", "supervielle": "supervielle", "santa fe": "santafe", "credicoop": "credicoop", "bancor": "bancor",
          "entre ríos": "entrerios", "yoy": "yoy", "comafi": "comafi", "buepp": "buepp", "san juan": "sanjuan",
          "santa cruz": "santacruz", "columbia": "columbia", "hipotecario": "hipotecario", "montemar": "montemar",
          "patagonia": "patagonia", "del sol": "sol", "provincia": "provincia", "naranja": "naranja"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def limpiar(t):
    for a, b in (("\\u003c", "<"), ("\\u003e", ">"), ("\\u0026", "&"), ('\\"', '"'), ("\\n", " "), ("\\t", " ")):
        t = t.replace(a, b)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).split())


def pesos(s):
    return int(s.replace(".", "").replace(",", ""))


def fecha(txt):
    m = re.search(r"(\d{1,2}) de (\w+) de (\d{4})", txt)
    return datetime.date(int(m[3]), MESES[m[2].lower()], int(m[1])).isoformat() if m and m[2].lower() in MESES else None


def leer_promo(slug, nombre):
    t = limpiar(get(f"{BASE}/promos/{slug}"))
    i = t.find("1. Condiciones generales")
    t = t[i:] if i >= 0 else t
    p = {"id": "modo-" + slug, "fuente": f"{BASE}/promos/{slug}", "nombre": nombre, "medio": "MODO (QR o botón de pago) con tarjeta de crédito, débito o prepaga",
         "canal": "presencial", "tipo": "reintegro", "revisar": []}
    low = nombre.lower()
    p["grupos"] = sorted({g for k, g in GRUPOS.items() if re.search(r"\b" + re.escape(k) + r"\b", low)})
    if re.search(r"online|botón de pago", t, re.I) and re.search(r"presencial|QR", t, re.I):
        p["canal"] = "presencial y online"
    m = re.search(r"(\d+)\s*% \([^)]*\) de (reintegro|descuento)", t)
    p["pct"] = int(m[1]) if m else None
    if m and m[2] == "descuento":
        p["tipo"] = "descuento en caja"
    m = re.search(r"tope de (?:reintegro|descuento) de hasta \$\s?([\d.]+)[^.]*?por (banco, )?por (mes|semana|día|transacción|compra)", t)
    if m:
        p["tope"], p["tope_por"], p["tope_por_banco"] = pesos(m[1]), {"transacción": "compra"}.get(m[3], m[3]), bool(m[2])
    else:
        p["tope"], p["tope_por"], p["tope_por_banco"] = None, None, False
        if not re.search(r"sin tope", t, re.I):
            p["revisar"].append("tope")
    m = re.search(r"monto mayor o igual a \$\s?([\d.]+)", t)
    p["minimo"] = pesos(m[1]) if m else 0
    m = re.search(r"los días ([A-ZÁÉÍÓÚ ,Yy]+?) en los comercios", t)
    p["dias"] = sorted({DIAS[d] for d in re.findall(r"[A-ZÁÉÍÓÚ]+", m[1].upper()) if d in DIAS}) if m else []
    if not p["dias"]:
        p["revisar"].append("dias")
    p["desde"] = p["hasta"] = None
    m = re.search(r"Vigencia (.*?) 3\.", t)
    if m:
        partes = m[1].split("hasta", 1)
        p["desde"], p["hasta"] = fecha(partes[0]), fecha(partes[1]) if len(partes) > 1 else None
    m = re.search(r"\d+\.\s*Entidades Adheridas (.*?) \d+\.\s*[A-ZÁÉÍÓÚ]", t)
    ents = m[1] if m else ""
    p["bancos"] = sorted({v for k, v in BANCOS.items() if re.search(r"\b" + re.escape(k), ents, re.I)})
    if not p["bancos"]:
        p["revisar"].append("bancos")
    m = re.search(r"Dentro de los (\d+) días", t)
    p["acredita_dias"] = int(m[1]) if m else None
    p["acumulable"] = bool(re.search(r"será acumulable", t, re.I))
    p["verificado"] = datetime.date.today().isoformat()
    p["estado"] = "revisar" if p["revisar"] or not p["grupos"] else "automatica"
    return p


def main():
    out = sys.argv[1]
    crudo = get(f"{BASE}/promos")
    items = re.findall(r'<li><a href="/promos/([^"]+)">([^<]+)</a>:\s*([^<]+)</li>', crudo)
    promos = []
    for slug, nombre, desc in items:
        texto = html.unescape(nombre + " " + desc).lower()
        if not re.search(r"super|vea|disco|jumbo|chango|anónima|anonima|carrefour|cordiez|libertad|mami|\bdia\b", texto):
            continue
        try:
            promos.append(leer_promo(slug, html.unescape(nombre)))
        except Exception as e:  # una promo rota no frena al resto
            print("error", slug, e, file=sys.stderr)
        time.sleep(1)  # ritmo bajo: una página por segundo
    json.dump({"actualizado": datetime.date.today().isoformat(), "fuente": f"{BASE}/promos", "promos": promos},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, len(promos), "promos;", sum(p["estado"] == "revisar" for p in promos), "para revisar", file=sys.stderr)


if __name__ == "__main__":
    main()
