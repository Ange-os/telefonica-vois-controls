/** Contenido institucional — Cooperativa Telefónica Merlo (agosto 2026) */

export const WHATSAPP_GENERAL = "5492656442919";
export const WHATSAPP_TURISMO = "5492665016854";

export const WHATSAPP_CONTRATAR =
  `https://wa.me/${WHATSAPP_GENERAL}?text=` +
  encodeURIComponent("Hola, quiero contratar un plan de internet de la Cooperativa Telefónica Merlo.");

/** Imágenes en frontend/public/assets/ — ver assets/README.md */
export const BRAND_ASSETS = {
  logo: "/assets/logo.png",
  bot: "/assets/bot.png",
  serviciosDefault: "/assets/servicios/default.png",
};

export const CAROUSEL_SLIDES = [
  {
    id: "s1",
    alt: "Departamento de Turismo — conectate y viajá con la Cooperativa",
    image: "/assets/carousel/slide-1.png",
    ctaAction: "open-chat",
  },
  {
    id: "s2",
    alt: "Conectividad que crece con vos — elegí tu plan",
    image: "/assets/carousel/slide-2.png",
    ctaAction: "scroll-packs",
  },
  {
    id: "s3",
    alt: "Impulsamos tu mundo digital — Abrir WebApp",
    image: "/assets/carousel/slide-3.png",
    ctaAction: "open-chat",
  },
];

export const SERVICIOS_COOP = [
  {
    id: "telefonia",
    label: "Telefonía",
    blurb: "Fija desde 1969, 24 hs, locales e internacionales.",
    prompt: "Quiero información sobre telefonía",
    vista: "telefonia",
    image: "/assets/servicios/telefonia.png",
  },
  {
    id: "internet",
    label: "Internet",
    blurb: "Fibra óptica (desde 2019) + ADSL.",
    prompt: "Quiero ver los planes de internet",
    vista: "internet",
    image: "/assets/servicios/internet.png",
  },
  {
    id: "television",
    label: "Televisión",
    blurb: "Analógica, Digital HD, DIBOX y AppTV.",
    prompt: "Quiero info de televisión",
    vista: "television",
    image: "/assets/servicios/television.png",
  },
  {
    id: "gnc",
    label: "GNC",
    blurb: "Estación propia +20 años, alianza Shell.",
    prompt: "Información sobre GNC",
    vista: "gnc",
    image: "/assets/servicios/gnc.png",
  },
  {
    id: "gas",
    label: "Gas envasado",
    blurb: "Garrafas y cilindros butano/propano.",
    prompt: "Quiero consultar gas envasado",
    vista: "gas",
    image: "/assets/servicios/gas.png",
  },
  {
    id: "merlo_tv",
    label: "Merlo TV",
    blurb: "Canal local, +20 años. Señal 2 / 15-1 / 990.",
    prompt: "Quiero ver Merlo TV / streaming",
    vista: "streaming",
    image: "/assets/servicios/merlo_tv.png",
  },
  {
    id: "turismo",
    label: "Turismo",
    blurb: "Paquetes nacionales e internacionales.",
    prompt: "Quiero ver la grilla de viajes / turismo",
    vista: "viajes",
    image: "/assets/servicios/turismo.png",
  },
  {
    id: "sepelio",
    label: "Sepelio",
    blurb: "Prepago con cobertura familiar.",
    prompt: "Información del servicio de sepelio",
    vista: "sepelio",
    image: "/assets/servicios/sepelio.png",
  },
];

export function servicioByKey(idOrVista) {
  return SERVICIOS_COOP.find((s) => s.id === idOrVista || s.vista === idOrVista) || null;
}

export const PACKS_INTERNET = [
  {
    id: "origen",
    nombre: "Origen",
    tier: "bronce",
    stars: "outline",
    mb: "300 MB",
    tagline: "Estabilidad para tu día a día.",
    detalle: "Navegación, redes sociales y trabajo remoto liviano.",
  },
  {
    id: "evolucion",
    nombre: "Evolución",
    tier: "plata",
    stars: "half",
    mb: "600 MB",
    tagline: "Potencia para múltiples dispositivos.",
    detalle: "Streaming 4K, gaming y hogares conectados.",
    destacado: true,
  },
  {
    id: "futuro",
    nombre: "Futuro",
    tier: "oro",
    stars: "solid",
    mb: "1000 MB",
    tagline: "Tecnología preparada para lo que viene.",
    detalle: "Máximo desempeño y proyección tecnológica.",
  },
];

export const COOPERATIVA_INFO = {
  nombre: "Cooperativa Telefónica Merlo",
  lema: "Avanzando junto a vos",
  fundacion: "1969",
  matricula: "Matrícula INAES N° 6678",
  presidente: "Prof. Franco Orqueida",
  descripcion:
    "Cooperativa que ofrece soluciones integrales de servicios con tecnología local de estándares globales.",
  mision:
    "Ofrecer servicios y soluciones integrales de calidad, gestionados con transparencia para el desarrollo social y tecnológico comunitario.",
  vision:
    "Posicionarse como referente regional en calidad y diversidad de servicios, destacándose por gestión moderna, eficiente y sostenible.",
  valores: [
    "Compromiso colectivo",
    "Cercanía con el socio",
    "Transparencia institucional",
    "Evolución continua",
  ],
};

export const NOVEDADES = [
  {
    id: 1,
    fecha: "2026-07-29",
    titulo: "Ganador de la Moto Blitz 110 0 km",
    texto:
      "En el día de hoy, 29 de julio, el Consejo de Administración de la Cooperativa Telefónica Merlo entregó la moto Blitz 110 0 km del sorteo institucional.",
    imagen: "/assets/novedades/n1.jpg",
  },
  {
    id: 2,
    fecha: "2026-07-16",
    titulo: "Firma del Convenio con la Municipalidad de Cortaderas",
    texto:
      "El 16 de julio se firmó un convenio de colaboración con la Municipalidad de Cortaderas.",
    imagen: "/assets/novedades/n2.jpg",
  },
  {
    id: 3,
    fecha: "2026-07-17",
    titulo: "Conversatorio «Mesa de Fraternidad Interreligiosa»",
    texto:
      "En el marco del 3er Merlo Activo, la cooperativa organizó un encuentro de diálogo comunitario.",
    imagen: "/assets/novedades/n3.jpg",
  },
  {
    id: 4,
    fecha: "2026-07-01",
    titulo: "Guía comercial abierta",
    texto: "Incorporación a la Guía Comercial de la cooperativa, abierta a comerciantes de la zona.",
    imagen: "/assets/novedades/n4.jpg",
  },
  {
    id: 5,
    fecha: "2025-05-12",
    titulo: "Reinauguración de Merlo TV",
    texto: "Nuevo estudio y equipamiento. El canal más grande de televisión del norte puntano.",
    imagen: "/assets/novedades/n5.jpg",
  },
];

export const UBICACION = {
  sede: "Sede central — Villa de Merlo, San Luis",
  lead: "Nuestra sede central en el corazón de Merlo, abierta para brindarte la atención personalizada que merecés.",
  direccion: "Poeta Agüero 770, Villa de Merlo, San Luis",
  horarios: "Lunes a viernes · 08:00 a 14:30 hs",
  mapaNota: "Poeta Agüero 770 — Atención al Cliente y Turismo (planta baja, of. 1).",
  mapsLink: "https://maps.app.goo.gl/PsyJ7fAJjtE3fwMp9",
  mapsEmbed:
    "https://maps.google.com/maps?q=Cooperativa+Telef%C3%B3nica+Merlo,+Poeta+Ag%C3%BCero+770,+Villa+de+Merlo,+San+Luis&hl=es&z=16&output=embed",
  telefonos: {
    atencion: "02656 – 478 000 / 476 459",
    cobranzas: "02656 – 472 418 / 472 410",
    internet: "02656 – 474 007",
    whatsapp: "2656 442919",
  },
  redes: {
    instagram: "@cooptelmerlo",
    facebook: "comunicacioncoop",
    youtube: "@merlotv5248",
  },
  portales: {
    autogestion: "https://micoopmerlosl.com.ar",
    correo: "https://correo.merlo-sl.com.ar/webmail/",
  },
};

export const SERVICIO_PAGINAS = {
  telefonia: {
    titulo: "Servicio de Telefonía",
    lead: "El servicio de telefonía fija de Cooperativa Telefónica Merlo combina tradición y modernidad para ofrecer una comunicación confiable desde su fundación en 1969. Garantiza una conexión estable las 24 horas, permitiendo llamadas locales e internacionales con calidad de sonido. La infraestructura confiable asegura una experiencia óptima en cada llamada. Ofrece flexibilidad en tarifas para adaptarse a las necesidades y presupuesto de los usuarios. Contratar el servicio es sencillo, con un equipo de atención al cliente siempre disponible. Este compromiso histórico sigue evolucionando para brindar conectividad esencial en la región.",
  },
  internet: {
    titulo: "Servicio de Internet / Fibra",
    lead: "La Cooperativa Telefónica Merlo ofrece un servicio de Internet por fibra óptica en el hogar de alta velocidad y confiabilidad, implementado en 2019 y en constante expansión.Este servicio proporciona una navegación más rápida y fluida, cubriendo múltiples áreas residenciales y comerciales en la localidad. Se prioriza la incorporación de nuevos hogares y comercios a esta tecnología avanzada, brindando la opción de paquetes integrados que combinan Internet, telefonía y televisión para una comunicación completa y entretenimiento. La fibra óptica garantiza una conexión de alta calidad y fidelidad en la transmisión de datos, y cada conexión incluye beneficios promocionales, como aumentos en la velocidad de megas y equipamientos adicionales. Este avance tecnológico refleja el compromiso de la cooperativa con la innovación en el ámbito de las telecomunicaciones, buscando proporcionar a la comunidad acceso a un servicio de vanguardia.",
  },
  television: {
    titulo: "Televisión",
    lead: "Bienvenido al servicio de televisión de la Cooperativa Telefónica Merlo. Un servicio que continúa avanzado en tecnología y así garantizar calidad de sonido e imagen con una amplia oferta de canales y contenido en calidad HD que abarca  películas, deportes, programas infantiles, documentales, noticias y más. Cada servicio tiene su propia distribución de señales televisivas y cada servicio tiene su grilla propia. Por más información sobre las condiciones de contratación escribir al 2656442919 o acercarse a las oficinas de Atención al Cliente, elegir un paquete, contratar y explorar un gran servicio."
  },
  gnc: {
    titulo: "Servicio de GNC",
    lead: "La Estación de Gas Comprimido (GNC) de la Cooperativa Telefónica Merlo, establecida en Villa de Merlo por más de 20 años, proporciona beneficios a los asociados al presentar la Tarjeta de Beneficios, incluyendo descuentos en la carga de GNC. La tarjeta es otorgada de forma gratuita a asociados con integración total de acciones, sin costo de mantenimiento ni fecha de vencimiento. Su adquisición es sencilla, realizándose en las oficinas de Atención al Cliente. Para más información o asociación a la Cooperativa, se brindan contactos y horarios de atención. La estación GNC está asociada a la multinacional Shell desde febrero de 2022."
  },
  gas: {
    titulo: "Servicio de Gas envasado",
    lead: "Garrafas y cilindros de butano y propano en diversas presentaciones, con depósito propio en Merlo."
    },
  sepelio: {
    titulo: "Servicio de Sepelio",
    lead: "Es un servicio especial que brinda la Cooperativa Telefónica Merlo.",
    cards: [
      {
        id: "intro",
        titulo: "Servicio de Sepelio",
        texto:
          "Es un servicio especial que brinda la Cooperativa Telefónica Merlo. Entendemos que acceder a un Servicio de Sepelio es una decisión difícil de tomar y comprendemos que debe preverse entre los miembros de una familia. La institución se ocupa y es responsable de solidarizarse con quienes atraviesan tal momento.",
      },
      {
        id: "modalidad",
        titulo: "Modalidad",
        texto:
          "Nuestro servicio de Sepelio funciona bajo la modalidad de sistema pre-pago y al cual pueden inscribirse el titular y los miembros de su familia convivientes como adicionales. Contamos con dos salas totalmente equipadas, una unidad de traslado y profesionales en el servicio a disposición. Todo pensado en quienes atraviesan esos momentos que naturalmente la vida nos hace afrontar.\n\nAsociarse al Servicio de Sepelio, tiene el beneficio de un descuento todos los meses y el acceso al alquiler de elementos de ortopedia y fisiatría.",
      },
      {
        id: "prestacion",
        titulo: "Prestación",
        texto:
          "Consiste en un ataúd cuyas características las establece anualmente el Consejo de Administración, con la opción de utilizar la sala de velatorio o realizar el servicio en el domicilio.\n\nProveemos el servicio de traslado del fallecido a Merlo (el radio de búsqueda sin cargo es de 200 km.), con carroza fúnebre y coche de acompañamiento.\n\nAdemás constatamos los impuestos municipales de introducción al cementerio, e incluimos responso religioso, aviso necrológico radial y el trámite ante el Registro Civil.\n\nNuestro servicio tiene cobertura en las ciudades de Merlo, Papagayos, La Cañada y La Paz (Córdoba).",
      },
      {
        id: "fisiatria",
        titulo: "Fisiatría",
        texto:
          "El área cuenta con elementos de fisiatría a disposición para asociados al Servicio de Sepelio (titular y el grupo familiar inscripto).\nSe brindan bajo la modalidad de alquiler mensual.",
      },
      {
        id: "elementos",
        titulo: "Elementos",
        texto: "Actualmente los elementos que dispone el Banco Ortopédico son:",
        lista: [
          "Andador fijo y de altura regulable",
          "Bastón fijo y bastón canadiense",
          "Muletas de niños y adultos",
          "Sillas de ruedas",
          "Sillas de ruedas de traslado",
          "Camas ortopédicas",
          "Botas ortopédicas",
        ],
      },
      {
        id: "galeria",
        titulo: "Galería de imágenes",
        imagenes: [
          "/assets/servicios/sepelio/sepelio-1.jpg",
          "/assets/servicios/sepelio/sepelio-2.jpg",
          "/assets/servicios/sepelio/sepelio-3.jpg",
          "/assets/servicios/sepelio/sepelio-4.jpg",
        ],
      },
    ],
  },
};

/** Destinos vigentes (agosto 2026) — fallback cuando se abre Turismo desde el index */
export const DESTINOS_TURISMO = [
  { id: "v1", origen: "Merlo", destino: "Búzios", fecha: "17 nov 2026", tipo: "Internacional" },
  { id: "v2", origen: "Merlo", destino: "Salvador de Bahía", fecha: "7 nov 2026", tipo: "Internacional" },
  {
    id: "v3",
    origen: "Merlo",
    destino: "Punta Cana + Bayahibe",
    fecha: "3 nov 2026",
    tipo: "Internacional",
  },
  {
    id: "v4",
    origen: "Merlo",
    destino: "Florianópolis",
    fecha: "Dic 2026, Ene–Mar 2027",
    tipo: "Internacional",
  },
  {
    id: "v5",
    origen: "Merlo",
    destino: "Camboriú",
    fecha: "Dic 2026, Ene–Mar 2027",
    tipo: "Internacional",
  },
  { id: "v6", origen: "Merlo", destino: "Aruba", fecha: "4 ene 2027", tipo: "Internacional" },
];

export const STREAMING_DEFAULT = {
  canal: "Merlo TV — El canal más grande del norte puntano",
  url_sugerida: "https://www.youtube.com/@merlotv5248",
  en_vivo: true,
  ahora: "Panorama Central — noticiero propio",
  telefono: "02656 – 476 122",
  instagram: "@cooptelmerlo",
  senales: [
    { canal: "Canal 2", grilla: "Analógica" },
    { canal: "Señal 15-1", grilla: "HD Abierta" },
    { canal: "Canal 990", grilla: "Digital DIBOX" },
  ],
  programacion: [
    { hora: "08:00", titulo: "Buen día Merlo", genero: "Magazine" },
    { hora: "12:00", titulo: "Panorama Central", genero: "Informativo" },
    { hora: "15:00", titulo: "Cultura y arte local", genero: "Cultural" },
    { hora: "18:00", titulo: "Cobertura de eventos comunitarios", genero: "Actualidad" },
    { hora: "21:00", titulo: "Producciones propias", genero: "Variedades" },
  ],
};
