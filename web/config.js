// Configuración de las cuentas. Si supabaseUrl queda vacío, la app funciona igual, sin cuentas:
// todo se guarda solo en el teléfono de cada persona.
// Los valores salen de Supabase → Project Settings → API. La «anon public key» es pública por diseño:
// lo que protege los datos son las reglas de supabase/esquema.sql. NUNCA pegar acá la «service_role».
window.CHANGUITO = {
  supabaseUrl: 'https://ezpwzwegywbcxyzaycfc.supabase.co',
  supabaseAnonKey: 'sb_publishable_FWh9ZCb_TVpIvYg3fU5vAQ_BB6X7XR0',  // «publishable key»: pública por diseño
  codigoEnEmail: false, // true cuando las plantillas de email muestren {{ .Token }} (requiere SMTP propio)
  google: false,        // true cuando esté activado «Sign in with Google» en Supabase
  responsable: '',      // nombre o razón social que responde por los datos (sale en la política de privacidad)
  contacto: '',         // email para consultas, pedidos de acceso y de baja
  servidores: 'São Paulo, Brasil'  // región elegida al crear el proyecto de Supabase
};
