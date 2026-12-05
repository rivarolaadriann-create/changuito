# Changuito: dónde, qué día y con qué tarjeta conviene hacer la compra

App web que cruza la lista del súper de una familia con los precios oficiales de cada sucursal
y las promos bancarias vigentes, y dice en qué súper, qué día y con qué banco conviene comprar.
Primera región: Córdoba Capital.

## Cómo funciona

```
SEPA (precios oficiales, diario) ──► extraer_region.py ──► armar_datos.py ──► web/data/precios.json ─┐
MODO (bases de promos)          ──► promos_modo.py  ──┐                                             ├─► web/index.html
promos_manual.json (equipo)     ──────────────────────┴► unir_promos.py ──► web/data/promos.json ──┘
```

- **Precios:** [SEPA](https://datos.produccion.gob.ar/dataset/sepa-precios), el sistema de la Secretaría de Comercio donde
  las cadenas grandes informan sus precios por sucursal. Licencia CC BY 4.0: se puede usar comercialmente citando la fuente.
  Se toma la mediana del precio de lista de cada formato de tienda en un radio de 12 km, y las ofertas de góndola vigentes.
- **Promos:** las de MODO se leen solas de sus bases y condiciones: porcentaje, tope, si el tope es por banco, compra mínima,
  días, vigencia, bancos adheridos y plazo del reintegro. Las de otros bancos se cargan a mano en `pipeline/promos_manual.json`
  con estado `sin confirmar` hasta que alguien lea las bases.
- **App:** un solo archivo HTML, sin servidor. Guarda la lista en el navegador; no pide cuenta ni datos de tarjetas.
  Se instala en el celular como una app (`manifest.webmanifest` e íconos), abre sin conexión con los últimos datos
  bajados (`sw.js`), comparte el resultado por WhatsApp y, si la persona lo permite, muestra la sucursal más cercana
  con un enlace al mapa. La ubicación se usa solo en el teléfono: no se guarda ni se envía a ningún lado.
  Avisa si los precios tienen más de 3 días. Las cuentas son opcionales (ver abajo).

## Correrlo

```bash
bash pipeline/actualizar.sh            # baja y procesa los datos de ayer (~330 MB de SEPA)
cd web && python3 -m http.server 8000  # abrir http://localhost:8000
```

Otra ciudad: `LAT=-32.95 LON=-60.65 RADIO_KM=12 bash pipeline/actualizar.sh` (Rosario).

## Publicarlo gratis con actualización diaria

1. Subir esta carpeta a un repositorio de GitHub.
2. En el repositorio: Settings → Pages → Source: «GitHub Actions».
3. La tarea `.github/workflows/actualizar.yml` corre todos los días a las 08:43 (hora de Argentina): baja los datos,
   arma los JSON y publica el sitio. También se puede correr a mano desde la pestaña Actions.

Costo: cero mientras el repositorio sea público. Con dominio propio, solo el dominio.

## Cuentas de usuario (opcional)

Sin configurar nada, la app funciona sin cuentas y todo queda en el teléfono de cada persona. Para que la gente pueda
crear una cuenta y ver sus bancos y su lista en cualquier dispositivo, se usa [Supabase](https://supabase.com) (gratis
hasta 50.000 usuarios activos por mes). Se entra con un código que llega por email, sin contraseña, o con Google.

1. Crear un proyecto en Supabase, en la región **South America (São Paulo)**.
2. *SQL Editor*: pegar `supabase/esquema.sql` y ejecutarlo. Crea la tabla `perfiles` con reglas para que cada
   persona solo pueda ver, cambiar o borrar lo suyo, y la función para borrar la cuenta desde la app.
3. *Authentication → URL Configuration*: en *Site URL* poner la dirección de la app (por ejemplo
   `https://usuario.github.io/changuito/`) y agregarla también en *Redirect URLs*.
4. *Authentication → Emails*: pegar `supabase/email_codigo.html` en las plantillas «Magic Link» y «Confirm signup»,
   con el asunto «Tu código para entrar a Changuito».
5. Envío de emails: el servicio que trae Supabase manda muy pocos por hora y sirve solo para probar. Antes de
   lanzar, configurar un SMTP propio (*Authentication → SMTP Settings*), por ejemplo Resend o Brevo, con un dominio propio.
6. Opcional, Google: *Authentication → Providers → Google*, con un cliente OAuth de Google Cloud. Después poner
   `google: true` en `web/config.js`.
7. Completar `web/config.js`: la URL del proyecto y la «anon public key» (*Project Settings → API*), y los datos de
   quien responde por los datos personales (`responsable`, `contacto`), que aparecen en `web/privacidad.html`.
   La «anon key» es pública por diseño; la «service_role» no se pone nunca en la página.

Qué se guarda: email, bancos y billeteras elegidos, súpers, lista, lo usado de cada tope, si quiere avisos y cuándo
aceptó la política. Nunca números de tarjeta, claves, saldos ni movimientos. La persona puede descargar sus datos,
cerrar sesión (se borran del teléfono) y borrar la cuenta desde «Tu cuenta». Si cambia la versión de la política
(`VPRIV` en `index.html`), se le pide aceptarla de nuevo.

Antes de abrir las cuentas al público: inscribir la base de datos en el Registro Nacional de Bases de Datos de la
Agencia de Acceso a la Información Pública (Ley 25.326) y hacer revisar `web/privacidad.html` por un abogado.

## Límites conocidos

- SEPA refleja lo que informan las cadenas; puede diferir de la góndola. Cordiez, Super Mami y Libertad no aparecían en el
  archivo del 4/12/2026, así que no se pueden comparar por precio hasta que informen o se consiga otra fuente.
- La web de Libertad hoy redirige a La Anónima.
- Disco y Vea no informan ofertas de góndola a SEPA; Carrefour y La Anónima sí.
- Las promos que no son de MODO necesitan revisión humana semanal.
- La primera vez muestra una compra de ejemplo con cuatro bancos comunes y un aviso que lo dice; el aviso se va
  cuando la persona cambia algo.
- Si los servidores de datos.produccion.gob.ar no responden desde GitHub, correr `actualizar.sh` en un servidor en Argentina.

## Aviso

No afiliado a ningún supermercado, banco ni a MODO. Datos orientativos; no es asesoramiento financiero.
Fuente de precios: SEPA, Secretaría de Comercio de la Nación (CC BY 4.0).
`web/vendor/supabase-2.120.0.js`: cliente de Supabase, licencia MIT (`web/vendor/LICENSE-supabase-js.txt`).
