/** Menú jerárquico de chips — acciones locales (sin LLM). */

import { SERVICIOS_COOP, SERVICIO_PAGINAS } from "./siteContent";

export function chipsRoot(isAuthenticated = false, isAdmin = false, rol = null) {
  if (isAdmin || rol === "admin") {
    return [
      { id: "admin", label: "Panel", action: "admin" },
      { id: "admin_reclamos", label: "Reclamos", action: "admin", section: "admin-reclamos" },
      { id: "admin_metricas", label: "Uso del asistente", action: "admin", section: "admin-metricas" },
      { id: "admin_viajes", label: "Turismo", action: "admin", section: "admin-viajes" },
      { id: "admin_guia", label: "Guía Telefónica", action: "admin", section: "admin-guia" },
      { id: "admin_novedad", label: "Publicar novedad", action: "admin", section: "admin-novedad" },
      { id: "guia", label: "Guía Telefónica", action: "guia" },
      { id: "servicios", label: "Servicios", action: "servicios" },
    ];
  }
  if (isAuthenticated) {
    return [
      { id: "facturas", label: "Facturas", action: "facturas" },
      { id: "reclamos", label: "Reclamos", action: "reclamos" },
      { id: "perfil", label: "Mi perfil", action: "perfil" },
      { id: "servicios", label: "Servicios", action: "servicios" },
    ];
  }
  return [
    { id: "register", label: "Registrarme", action: "register", cta: true },
    { id: "login", label: "Entrar", action: "login" },
    { id: "facturas", label: "Facturas", action: "facturas" },
    { id: "reclamos", label: "Reclamos", action: "reclamos" },
    { id: "servicios", label: "Servicios", action: "servicios" },
  ];
}

/** Nivel 2: catálogo de servicios */
export const CHIPS_SERVICIOS = [
  ...SERVICIOS_COOP.map((s) => ({
    id: s.id,
    label: s.label,
    action: "servicio",
    vista: s.vista,
    servicioId: s.id,
  })),
  { id: "guia", label: "Guía Telefónica", action: "guia" },
];

export const CHIP_MENU = { id: "menu", label: "Menú", action: "menu" };
export const CHIP_SERVICIOS_BACK = { id: "servicios", label: "Servicios", action: "servicios" };

export const TEMPLATES = {
  welcome:
    "¡Hola! Soy el asistente de la Cooperativa Telefónica Merlo — Avanzando junto a vos. Si es la primera vez que ingresás, te puedo guiar para registrarte con el número de cuenta de tu factura. También podés iniciar sesión o consultar servicios. Tocá el micrófono y hablame: por ejemplo «¿cuánto sale el internet?» o «no tengo internet en Belgrano 210».",
  welcomeAuth:
    "Ya tenés sesión iniciada. Elegí un trámite o explorá los servicios.",
  welcomeUser:
    "Sesión de usuario. Podés ver facturas de tu cuenta, cargar reclamos o consultar servicios.",
  welcomeAdmin:
    "Sesión de administración. Elegí una gestión; el panel se abre en pantalla.",
  menu: "¿Qué necesitás hacer?",
  menuAdmin: "Gestiones de administración. Tocá un chip para abrir el panel.",
  servicios:
    "Estos son nuestros servicios. Tocá uno para ver el detalle en pantalla.",
  login: "Ingresá con tu usuario o número de socio y contraseña.",
  loginForFacturas: "Para ver facturas, ingresá con tu usuario o número de socio.",
  loginForReclamos: "Para cargar un reclamo, ingresá con tu usuario o número de socio.",
  register:
    "Si es la primera vez, creá un usuario vinculado al número de cuenta de tu factura. El DNI debe coincidir con el del titular del servicio.",
  facturas: "Te muestro tu perfil y facturas en pantalla.",
  perfil: "Acá está tu perfil.",
  admin: "Panel de administración: reclamos, guía telefónica, turismo y novedades.",
  reclamos: "Completá el formulario de reclamo. La ubicación es opcional.",
  guia: "Abrí la Guía Telefónica en pantalla. Podés buscar por nombre, teléfono o dirección.",
  afterLogin: "Listo, ya estás autenticado/a.",
  afterLoginAdmin: "Listo. Abrí el panel de administración.",
};

export function plantillaServicio(vista) {
  const page = SERVICIO_PAGINAS[vista];
  if (!page) {
    if (vista === "streaming") {
      return "Abrí Merlo TV en pantalla: señales, programación y contacto.";
    }
    if (vista === "viajes") {
      return "Abrí Turismo en pantalla: paquetes vigentes y detalle de cada viaje.";
    }
    if (vista === "guia_telefonica" || vista === "guia_comercial") {
      return "Abrí la Guía Telefónica: contactos con nombre, teléfono y dirección.";
    }
    return "Te muestro el servicio en pantalla.";
  }
  return `${page.lead}`;
}

/** Mismo esquema que el backend — formulario local sin llamar al LLM */
export const FORM_RECLAMO = {
  nombre: "reclamo",
  campos: [
    { name: "nombre", label: "Nombre", type: "text", required: true },
    { name: "apellido", label: "Apellido", type: "text", required: true },
    { name: "reclamo", label: "Reclamo", type: "textarea", required: true },
    { name: "direccion", label: "Dirección", type: "text", required: true },
    { name: "referencia", label: "Referencia", type: "text", required: false },
    {
      name: "telefono_contacto",
      label: "Teléfono / WhatsApp",
      type: "tel",
      required: false,
    },
    {
      name: "ubicacion",
      label: "Usar mi ubicación",
      type: "geolocation",
      required: false,
    },
  ],
};

export function chipsTrasServicio() {
  return [CHIP_MENU, CHIP_SERVICIOS_BACK];
}
