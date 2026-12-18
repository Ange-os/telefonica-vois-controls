from __future__ import annotations

from typing import Any

from app.agente.tools.auth_tools import is_admin_token, rol_from_token, socio_id_from_token
from app.agente.tools.registry import Tool, ToolRegistry
from app.repositories import guia_repo, reclamo_repo, socio_repo, viaje_repo
from app.services import pago_service, user_service


async def pedir_form_reclamo(
    token: str | None = None,
    reclamo: str | None = None,
    direccion: str | None = None,
    referencia: str | None = None,
    telefono_contacto: str | None = None,
    nombre: str | None = None,
    apellido: str | None = None,
    **_: Any,
) -> dict[str, Any]:
    """Abre el formulario; si el usuario dictó datos, viajan como valores a revisar (no se envía nada)."""
    valores: dict[str, str] = {}
    socio_id = socio_id_from_token(token)
    if socio_id:
        socio = socio_repo.get_by_id(socio_id)
        if socio and (socio.get("rol") or "socio") != "admin":
            partes = (socio.get("nombre") or "").split()
            if partes:
                valores["nombre"] = partes[0]
                valores["apellido"] = " ".join(partes[1:])
            if socio.get("telefono"):
                valores["telefono_contacto"] = str(socio["telefono"])
    dictados = {
        "nombre": nombre,
        "apellido": apellido,
        "reclamo": reclamo,
        "direccion": direccion,
        "referencia": referencia,
        "telefono_contacto": telefono_contacto,
    }
    dictado = False
    for k, v in dictados.items():
        if v and str(v).strip():
            valores[k] = str(v).strip()[:500]
            if k in ("reclamo", "direccion", "referencia"):
                dictado = True
    contenido = (
        "Armé el reclamo con lo que me contaste. Revisalo, completá lo que falte y tocá Enviar."
        if dictado
        else "Completá el formulario de reclamo. La ubicación es opcional."
    )
    return {
        "ok": True,
        "tipo": "formulario",
        "contenido": contenido,
        "formulario": {
            "nombre": "reclamo",
            "valores": valores,
            "campos": [
                {"name": "nombre", "label": "Nombre", "type": "text", "required": True},
                {"name": "apellido", "label": "Apellido", "type": "text", "required": True},
                {"name": "reclamo", "label": "Reclamo", "type": "textarea", "required": True},
                {"name": "direccion", "label": "Dirección", "type": "text", "required": True},
                {"name": "referencia", "label": "Referencia", "type": "text", "required": False},
                {"name": "telefono_contacto", "label": "Teléfono / WhatsApp", "type": "tel", "required": False},
                {"name": "ubicacion", "label": "Usar mi ubicación", "type": "geolocation", "required": False},
            ],
        },
    }


async def crear_reclamo(
    token: str | None = None,
    nombre: str = "",
    apellido: str = "",
    reclamo: str = "",
    direccion: str = "",
    referencia: str | None = None,
    latitud: float | None = None,
    longitud: float | None = None,
    telefono_contacto: str | None = None,
    **_: Any,
) -> dict[str, Any]:
    if not all([nombre, apellido, reclamo, direccion]):
        return {"ok": False, "error": "Faltan campos obligatorios", "suggest_form": True}
    socio_id = socio_id_from_token(token)
    row = reclamo_repo.create(
        {
            "socio_id": socio_id,
            "nombre": nombre,
            "apellido": apellido,
            "reclamo": reclamo,
            "direccion": direccion,
            "referencia": referencia,
            "latitud": latitud,
            "longitud": longitud,
            "telefono_contacto": telefono_contacto,
        }
    )
    return {
        "ok": True,
        "tipo": "texto",
        "contenido": f"Reclamo #{row['id']} registrado. Te contactaremos a la brevedad.",
        "datos": {
            "ticket": row["id"],
            "maps_url": reclamo_repo.maps_url(row),
            "whatsapp_url": reclamo_repo.whatsapp_url(row),
        },
    }


async def buscar_comercios(
    token: str | None = None,
    busqueda: str | None = None,
    rubro: str | None = None,
    **_: Any,
) -> dict[str, Any]:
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
        "contenido": f"Encontré {len(contactos)} contacto(s) en la Guía Telefónica.",
        "datos": {"contactos": contactos, "filtros": {"busqueda": busqueda}},
    }


async def pedir_form_comercio(token: str | None = None, **_: Any) -> dict[str, Any]:
    return await buscar_comercios(token=token)


async def registrar_comercio(token: str | None = None, **_: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "tipo": "texto",
        "vista": "guia_telefonica",
        "contenido": (
            "La Guía Telefónica es solo consulta (nombre, teléfono y dirección). "
            "Para agregar un contacto, un administrador puede cargarlo desde el panel."
        ),
    }


async def mostrar_admin_seccion(
    token: str | None = None,
    seccion: str = "admin-reclamos",
    **_: Any,
) -> dict[str, Any]:
    if not is_admin_token(token):
        return {
            "ok": False,
            "error": "auth_required",
            "suggest_form": True,
            "message": "Esta gestión requiere sesión de administrador.",
        }
    key = (seccion or "admin-reclamos").strip()
    aliases = {
        "reclamos": "admin-reclamos",
        "admin-reclamos": "admin-reclamos",
        "viajes": "admin-viajes",
        "turismo": "admin-viajes",
        "admin-viajes": "admin-viajes",
        "guia": "admin-guia",
        "guia-telefonica": "admin-guia",
        "admin-guia": "admin-guia",
        "novedad": "admin-novedad",
        "novedades": "admin-novedad",
        "admin-novedad": "admin-novedad",
        "metricas": "admin-metricas",
        "estadisticas": "admin-metricas",
        "admin-metricas": "admin-metricas",
    }
    section = aliases.get(key, key)
    count = 0
    if section == "admin-reclamos":
        count = len(reclamo_repo.list_all())
        contenido = (
            f"Hay {count} reclamo(s). Te abro el panel y despliego la sección."
            if count
            else "No hay reclamos cargados. Te abro igual la sección del panel."
        )
    elif section == "admin-viajes":
        count = len(viaje_repo.list_all_admin())
        contenido = (
            f"Hay {count} paquete(s) de turismo cargados. Te abro el panel para gestionar viajes."
            if count
            else "Todavía no hay viajes cargados. Te abro el formulario del panel."
        )
    elif section == "admin-guia":
        count = len(guia_repo.list_all())
        contenido = (
            f"Hay {count} contacto(s) en la Guía Telefónica. Te abro la sección del panel."
            if count
            else "La guía está vacía. Te abro la sección para cargar contactos."
        )
    elif section == "admin-metricas":
        contenido = "Te abro el panel con el uso del asistente: consultas, voz y temas más pedidos."
    else:
        contenido = "Te abro el formulario para escribir o editar una novedad."
        section = "admin-novedad"

    return {
        "ok": True,
        "tipo": "datos",
        "vista": "admin",
        "contenido": contenido,
        "datos": {"section": section, "expand": True, "count": count},
    }


async def descargar_boletas_pendientes(token: str | None = None, **_: Any) -> dict[str, Any]:
    socio_id = socio_id_from_token(token)
    if not socio_id:
        return {
            "ok": False,
            "error": "auth_required",
            "suggest_form": True,
            "message": "Para descargar boletas necesitás iniciar sesión.",
        }
    try:
        facturas = user_service.list_facturas(socio_id)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(getattr(exc, "detail", exc))}

    pendientes = [
        f
        for f in facturas
        if (f.get("estado") or "") in ("pendiente", "vencida")
    ]
    if not pendientes:
        return {
            "ok": True,
            "tipo": "texto",
            "vista": "perfil",
            "contenido": "No tenés boletas pendientes para descargar.",
            "datos": {"facturas": facturas, "boleta_ids": []},
        }

    ids = [int(f["id"]) for f in pendientes]
    n = len(ids)
    return {
        "ok": True,
        "tipo": "accion",
        "vista": "perfil",
        "contenido": (
            f"Descargué {n} boleta(s) pendiente(s) como archivo. Revisá tu carpeta de descargas."
            if n > 1
            else "Descargué tu boleta pendiente como archivo. Revisá tu carpeta de descargas."
        ),
        "datos": {
            "boleta_ids": ids,
            "section": "perfil-deudas",
            "expand": True,
            "facturas": [
                {
                    **f,
                    "monto": float(f["monto"]),
                    "vencimiento": f["vencimiento"].isoformat() if f.get("vencimiento") else None,
                }
                for f in facturas
            ],
        },
        "accion": {
            "tipo": "descargar_boletas",
            "label": "Descargar de nuevo",
            "factura_ids": ids,
            "auto_print": False,
        },
    }


async def ofrecer_pago_factura(
    token: str | None = None,
    factura_id: int | None = None,
    **_: Any,
) -> dict[str, Any]:
    socio_id = socio_id_from_token(token)
    if not socio_id:
        return {"ok": False, "error": "auth_required", "suggest_form": True}
    if not factura_id:
        return {
            "ok": False,
            "error": "Indicá el ID de factura a pagar (elegila en Mi perfil).",
            "vista": "perfil",
        }
    try:
        info = pago_service.pago_info(socio_id, int(factura_id))
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(getattr(exc, "detail", exc))}
    return {
        "ok": True,
        "tipo": "accion",
        "vista": "perfil",
        "contenido": info["contenido"],
        "datos": {"factura": info["factura"], "boleta_path": info["boleta_path"]},
        "accion": {
            "tipo": "pago_mercadopago",
            "label": "Pagar con Mercado Pago",
            "url": info["pago_url"],
            "factura_id": info["factura"]["id"],
        },
    }


def register_extra_tools(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="pedir_form_reclamo",
            description=(
                "Muestra formulario de reclamo técnico/servicio en el chat. Si el usuario ya contó el "
                "problema o la dirección, pasalos como argumentos para prellenar el formulario "
                "(no inventes datos que no dijo). La persona siempre revisa y confirma antes de enviar."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "reclamo": {"type": "string", "description": "Qué problema tiene, en sus palabras"},
                    "direccion": {"type": "string"},
                    "referencia": {"type": "string"},
                    "telefono_contacto": {"type": "string"},
                    "nombre": {"type": "string"},
                    "apellido": {"type": "string"},
                },
                "additionalProperties": False,
            },
            fn=pedir_form_reclamo,
        )
    )
    registry.register(
        Tool(
            name="crear_reclamo",
            description="Registra un reclamo con los datos del formulario.",
            parameters={
                "type": "object",
                "properties": {
                    "nombre": {"type": "string"},
                    "apellido": {"type": "string"},
                    "reclamo": {"type": "string"},
                    "direccion": {"type": "string"},
                    "referencia": {"type": "string"},
                    "latitud": {"type": "number"},
                    "longitud": {"type": "number"},
                    "telefono_contacto": {"type": "string"},
                },
                "required": ["nombre", "apellido", "reclamo", "direccion"],
                "additionalProperties": False,
            },
            fn=crear_reclamo,
            interna=True,  # solo se ejecuta cuando la persona confirma el formulario (__RECLAMO__)
        )
    )
    registry.register(
        Tool(
            name="pedir_form_comercio",
            description="Formulario para que un socio registre un comercio (queda pendiente).",
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=pedir_form_comercio,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="registrar_comercio",
            description="Envía alta de comercio pendiente de aprobación admin.",
            parameters={
                "type": "object",
                "properties": {
                    "nombre": {"type": "string"},
                    "rubro": {"type": "string"},
                    "direccion": {"type": "string"},
                    "telefono": {"type": "string"},
                    "beneficio": {"type": "string"},
                },
                "required": ["nombre", "rubro", "direccion"],
                "additionalProperties": False,
            },
            fn=registrar_comercio,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="buscar_comercios",
            description="Busca en la Guía Telefónica y abre vista guia_telefonica.",
            parameters={
                "type": "object",
                "properties": {
                    "busqueda": {"type": "string"},
                    "rubro": {"type": "string"},
                },
                "additionalProperties": False,
            },
            fn=buscar_comercios,
        )
    )
    registry.register(
        Tool(
            name="mostrar_admin_seccion",
            description=(
                "Solo admin: abre el panel de administración y despliega una sección. "
                "seccion: admin-reclamos | admin-viajes | admin-guia | admin-novedad "
                "(o aliases reclamos, viajes, guia, novedad). "
                "Usar cuando el admin pide ver reclamos, turismo, guía telefónica o escribir una novedad."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "seccion": {
                        "type": "string",
                        "description": "admin-reclamos | admin-viajes | admin-guia | admin-novedad | admin-metricas",
                    }
                },
                "required": ["seccion"],
                "additionalProperties": False,
            },
            fn=mostrar_admin_seccion,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="descargar_boletas_pendientes",
            description=(
                "Socio: descarga como archivo las boletas de facturas pendientes o vencidas. "
                "Usar cuando pide descargar, bajar o facturas/boletas que debe."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=descargar_boletas_pendientes,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="ofrecer_pago_factura",
            description=(
                "Ofrece botón de pago Mercado Pago demo para una factura_id del socio. "
                "Usar cuando el usuario quiere pagar una factura concreta."
            ),
            parameters={
                "type": "object",
                "properties": {"factura_id": {"type": "integer"}},
                "required": ["factura_id"],
                "additionalProperties": False,
            },
            fn=ofrecer_pago_factura,
            requires_auth=True,
        )
    )
