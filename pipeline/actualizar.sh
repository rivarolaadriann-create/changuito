#!/usr/bin/env bash
# Actualiza los precios (SEPA) y las promos (MODO) de la región. Correr una vez por día.
# Variables opcionales: DIA (lunes..domingo; por defecto, ayer), LAT, LON, RADIO_KM.
set -euo pipefail
cd "$(dirname "$0")"
TMP="${TMPDIR:-/tmp}/changuito"; mkdir -p "$TMP"
DIA="${DIA:-$(python3 -c "import datetime as d;print(['lunes','martes','miercoles','jueves','viernes','sabado','domingo'][(d.date.today()-d.timedelta(days=1)).weekday()])")}"
URL=$(curl -fsSL https://datos.produccion.gob.ar/dataset/sepa-precios | grep -oE "https://[^\"]+/sepa_${DIA}\.zip" | head -1)
echo "Bajando $URL"
for i in 1 2 3 4; do
  rm -f "$TMP/sepa.zip"
  if curl -fsSL --speed-limit 20000 --speed-time 45 -m 1500 -o "$TMP/sepa.zip" "$URL" && unzip -tq "$TMP/sepa.zip"; then break; fi
  echo "Reintento $i"; sleep 30
done
unzip -tq "$TMP/sepa.zip"
python3 extraer_region.py "$TMP/sepa.zip" "$TMP/region.csv" "${LAT:--31.4167}" "${LON:--64.1833}" "${RADIO_KM:-12}"
python3 armar_datos.py "$TMP/region.csv" ../web/data/precios.json 3
python3 promos_modo.py "$TMP/promos_modo.json"
python3 unir_promos.py "$TMP/promos_modo.json" promos_manual.json ../web/data/promos.json
