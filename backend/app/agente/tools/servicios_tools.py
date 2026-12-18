from __future__ import annotations

from typing import Any

from app.agente.tools.registry import Tool, ToolRegistry

VIAJES_DEMO = [
    {
        "id": "v1",
        "origen": "Merlo",
        "destino": "Búzios",
        "fecha": "17 nov 2026",
        "dias": "17 nov 2026",
        "hora": "17 nov 2026",
        "empresa": "Turismo Coop",
        "tipo": "Internacional",
    },
    {
        "id": "v2",
        "origen": "Merlo",
        "destino": "Salvador de Bahía",
        "fecha": "7 nov 2026",
        "dias": "7 nov 2026",
        "hora": "7 nov 2026",
        "empresa": "Turismo Coop",
        "tipo": "Internacional",
    },
    {
        "id": "v3",
        "origen": "Merlo",
        "destino": "Punta Cana + Bayahibe",
        "fecha": "3 nov 2026",
        "dias": "3 nov 2026",
        "hora": "3 nov 2026",
        "empresa": "Turismo Coop",
        "tipo": "Internacional",
    },
    {
        "id": "v4",
        "origen": "Merlo",
        "destino": "Florianópolis",
        "fecha": "Dic 2026, Ene–Mar 2027",
        "dias": "Dic 2026, Ene–Mar 2027",
        "hora": "Dic 2026",
        "empresa": "Turismo Coop",
        "tipo": "Internacional",
    },
    {
        "id": "v5",
        "origen": "Merlo",
        "destino": "Camboriú",
        "fecha": "Dic 2026, Ene–Mar 2027",
        "dias": "Dic 2026, Ene–Mar 2027",
        "hora": "Dic 2026",
        "empresa": "Turismo Coop",
        "tipo": "Internacional",
    },
    {
        "id": "v6",
        "origen": "Merlo",
        "destino": "Aruba",
        "fecha": "4 ene 2027",
        "dias": "4 ene 2027",
        "hora": "4 ene 2027",
        "empresa": "Turismo Coop",
        "tipo": "Internacional",
    },
]

COMERCIOS_DEMO = [
    {
        "id": "c1",
        "nombre": "Farmacia del Valle",
        "rubro": "Salud",
        "direccion": "Av. del Sol 120",
        "telefono": "2664-555101",
        "beneficio": "10% con carnet de socio",
    },
    {
        "id": "c2",
        "nombre": "Mercado Serrano",
        "rubro": "Almacén",
        "direccion": "San Martín 45",
        "telefono": "2664-555202",
        "beneficio": "Envío gratis +$5000",
    },
    {
        "id": "c3",
        "nombre": "TecnoMerlo",
        "rubro": "Electrónica",
        "direccion": "Pedernera 88",
        "telefono": "2664-555303",
        "beneficio": "12 cuotas sin interés",
    },
    {
        "id": "c4",
        "nombre": "Café La Terminal",
        "rubro": "Gastronomía",
        "direccion": "Terminal de ómnibus",
        "telefono": "2664-555404",
        "beneficio": "2x1 en medialunas (mañana)",
    },
]

STREAMING_DEMO = {
    "canal": "Merlo TV — El canal más grande del norte puntano",
    "url_sugerida": "https://www.youtube.com/@merlotv5248",
    "en_vivo": True,
    "ahora": "Panorama Central — noticiero propio",
    "telefono": "02656 – 476 122",
    "instagram": "@cooptelmerlo",
    "senales": [
        {"canal": "Canal 2", "grilla": "Analógica"},
        {"canal": "Señal 15-1", "grilla": "HD Abierta"},
        {"canal": "Canal 990", "grilla": "Digital DIBOX"},
    ],
    "programacion": [
        {"hora": "08:00", "titulo": "Buen día Merlo", "genero": "Magazine"},
        {"hora": "12:00", "titulo": "Panorama Central", "genero": "Informativo"},
        {"hora": "15:00", "titulo": "Cultura y arte local", "genero": "Cultural"},
        {"hora": "18:00", "titulo": "Cobertura de eventos comunitarios", "genero": "Actualidad"},
        {"hora": "21:00", "titulo": "Producciones propias", "genero": "Variedades"},
    ],
}

SERVICIO_PAGINAS = {
    "telefonia": "Telefonía fija desde 1969, 24 hs. Tel: 02656 – 475 200.",
    "internet": "Fibra desde 2019: Origen 300 MB, Evolución 600 MB, Futuro 1000 MB. Tel: 02656 – 474 007.",
    "television": "Grillas Analógica, HD, DIBOX y AppTV. Tel: 02656 – 475 600 · WA 2656 442919.",
    "gnc": "Estación +20 años, alianza Shell. Tarjeta de Beneficios. Tel: 02656 – 474 051.",
    "gas": "Garrafas y cilindros butano/propano. Depósito en Merlo. Tel: 02656 – 475 077.",
    "sepelio": "Prepago con cobertura familiar y fisiatría. Tel: 02656 – 478 455 / 475 959.",
}


def _filtro_viajes(destino: str | None = None, origen: str | None = None) -> list[dict[str, Any]]:
    rows = VIAJES_DEMO
    if destino:
        d = destino.lower()
        rows = [v for v in rows if d in v["destino"].lower()]
    if origen:
        o = origen.lower()
        rows = [v for v in rows if o in v["origen"].lower()]
    return rows


def _filtro_comercios(rubro: str | None = None, q: str | None = None) -> list[dict[str, Any]]:
    rows = COMERCIOS_DEMO
    if rubro:
        r = rubro.lower()
        rows = [c for c in rows if r in c["rubro"].lower()]
    if q:
        query = q.lower()
        rows = [
            c
            for c in rows
            if query in c["nombre"].lower()
            or query in c["rubro"].lower()
            or query in c["direccion"].lower()
        ]
    return rows


async def mostrar_viajes(
    token: str | None = None,
    destino: str | None = None,
    origen: str | None = None,
    **_: Any,
) -> dict[str, Any]:
    from app.repositories import viaje_repo

    rows = viaje_repo.list_activos()
    if destino:
        d = destino.lower()
        rows = [v for v in rows if d in v["titulo"].lower() or d in (v.get("subtitulo") or "").lower()]
    if origen:
        o = origen.lower()
        rows = [v for v in rows if o in (v.get("aereos_texto") or "").lower()]
    filtro = []
    if origen:
        filtro.append(f"origen≈{origen}")
    if destino:
        filtro.append(f"destino≈{destino}")
    extra = f" ({', '.join(filtro)})" if filtro else ""
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "viajes",
        "contenido": f"Te muestro Turismo{extra}. Elegí un paquete para ver el detalle.",
        "datos": {"viajes": rows, "filtros": {"origen": origen, "destino": destino}},
    }


async def mostrar_guia_comercial(
    token: str | None = None,
    rubro: str | None = None,
    busqueda: str | None = None,
    **_: Any,
) -> dict[str, Any]:
    from app.repositories import guia_repo

    del rubro
    rows = guia_repo.list_activos(q=busqueda)
    contactos = [
        {
            "id": r["id"],
            "nombre": r["nombre"],
            "telefono": r.get("telefono"),
            "direccion": r["direccion"],
        }
        for r in rows
    ]
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "guia_telefonica",
        "contenido": "Acá está la Guía Telefónica. Podés buscar por nombre, teléfono o dirección.",
        "datos": {"contactos": contactos, "filtros": {"busqueda": busqueda}},
    }


async def mostrar_streaming(token: str | None = None, **_: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "streaming",
        "contenido": "Abrí Merlo TV / streaming. La programación está en pantalla.",
        "datos": {"streaming": STREAMING_DEMO},
    }


async def mostrar_servicio(
    token: str | None = None,
    servicio: str = "internet",
    **_: Any,
) -> dict[str, Any]:
    key = (servicio or "internet").lower().strip()
    if key in ("turismo", "viajes", "colectivo"):
        return await mostrar_viajes(token=token)
    if key in ("merlo_tv", "merlotv", "tv_coop", "streaming"):
        return await mostrar_streaming(token=token)
    if key not in SERVICIO_PAGINAS:
        key = "internet"
    return {
        "ok": True,
        "tipo": "datos",
        "vista": key,
        "contenido": f"Te muestro {key.replace('_', ' ')}. {SERVICIO_PAGINAS[key]}",
        "datos": {"servicio": key},
    }


# objetivo -> (vista, id del elemento en pantalla, texto, requiere sesión)
OBJETIVOS_PANTALLA = {
    "packs-internet": ("home", "packs-internet", "Acá están los planes de internet. Para contratar, tocá el botón y seguís por WhatsApp.", False),
    "servicios": ("home", "nuestros-servicios", "Estos son los servicios de la cooperativa.", False),
    "novedades": ("home", "novedades", "Te marco las novedades de la cooperativa.", False),
    "ubicacion": ("home", "donde-estamos", "Te marco dónde estamos y cómo llegar.", False),
    "cooperativa": ("home", "nuestra-cooperativa", "Te marco quiénes somos: misión, visión y valores.", False),
    "deudas": ("perfil", "perfil-deudas", "Te marco tus deudas y facturas pendientes.", True),
    "tramites": ("perfil", "perfil-tramites", "Te marco el estado de tus trámites.", True),
}


async def senalar_en_pantalla(
    token: str | None = None,
    objetivo: str = "packs-internet",
    **_: Any,
) -> dict[str, Any]:
    clave = (objetivo or "").strip().lower()
    if clave not in OBJETIVOS_PANTALLA:
        return {"ok": False, "error": "No sé señalar eso. Podés pedirme planes, servicios, novedades, ubicación, deudas o trámites."}
    vista, elemento, texto, requiere_sesion = OBJETIVOS_PANTALLA[clave]
    if requiere_sesion and not token:
        return {
            "ok": False,
            "error": "auth_required",
            "suggest_form": True,
            "message": "Para mostrarte eso necesitás iniciar sesión.",
        }
    datos: dict[str, Any] = {"foco": elemento}
    if vista == "perfil":
        datos.update({"section": elemento, "expand": True})
    return {"ok": True, "tipo": "datos", "vista": vista, "contenido": texto, "datos": datos}


async def mostrar_inicio(token: str | None = None, **_: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "tipo": "texto",
        "vista": "home",
        "contenido": (
            "Volviste al inicio. En pantalla están el carrusel, servicios, packs de internet, "
            "misión/visión y novedades. También podés pedir Turismo, Merlo TV o tu perfil."
        ),
        "datos": {
            "servicios": [
                {"id": "telefonia", "label": "Telefonía"},
                {"id": "internet", "label": "Internet"},
                {"id": "television", "label": "Televisión"},
                {"id": "gnc", "label": "GNC"},
                {"id": "gas", "label": "Gas envasado"},
                {"id": "streaming", "label": "Merlo TV"},
                {"id": "viajes", "label": "Turismo"},
                {"id": "sepelio", "label": "Sepelio"},
            ]
        },
    }


def register_servicios_tools(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="mostrar_viajes",
            description=(
                "Abre Turismo / grilla de viajes. Usar para turismo, viajes, colectivos u horarios."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "destino": {"type": "string"},
                    "origen": {"type": "string"},
                },
                "additionalProperties": False,
            },
            fn=mostrar_viajes,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="mostrar_guia_comercial",
            description="Abre la Guía Telefónica (nombre, teléfono, dirección).",
            parameters={
                "type": "object",
                "properties": {
                    "rubro": {"type": "string"},
                    "busqueda": {"type": "string"},
                },
                "additionalProperties": False,
            },
            fn=mostrar_guia_comercial,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="mostrar_streaming",
            description="Abre Merlo TV / streaming y programación.",
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=mostrar_streaming,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="mostrar_servicio",
            description=(
                "Abre servicio institucional: telefonia | internet | television | gnc | gas | sepelio."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "servicio": {
                        "type": "string",
                        "enum": ["telefonia", "internet", "television", "gnc", "gas", "sepelio"],
                    }
                },
                "required": ["servicio"],
                "additionalProperties": False,
            },
            fn=mostrar_servicio,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="mostrar_inicio",
            description="Vuelve al index institucional (home).",
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=mostrar_inicio,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="senalar_en_pantalla",
            description=(
                "Lleva al usuario a una parte de la página y la resalta mientras la explicás. Usala cuando "
                "pregunte por planes/precios de internet, servicios, novedades, dónde están/cómo llegar, "
                "quiénes son, o (con sesión) sus deudas o trámites."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "objetivo": {
                        "type": "string",
                        "enum": list(OBJETIVOS_PANTALLA.keys()),
                    }
                },
                "required": ["objetivo"],
                "additionalProperties": False,
            },
            fn=senalar_en_pantalla,
            requires_auth=False,
        )
    )
