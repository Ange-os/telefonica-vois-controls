from __future__ import annotations

import re
from typing import Any

from app.agente.tools.auth_tools import rol_from_token
from app.agente.tools.registry import ToolRegistry, parse_tool_args


def clasificar_intencion(mensaje: str, *, rol: str = "anon") -> str:
    text = mensaje.lower().strip()
    is_admin = rol == "admin"

    if re.search(r"\b(login|iniciar sesi[oó]n|ingresar|entrar|autentic)", text):
        return "login"
    if re.search(
        r"\b(registr(arme|arse|o|ate)|crear usuario|alta de usuario|primera vez)\b",
        text,
    ):
        return "registro"

    # Descarga de boletas (socio) — antes que listar_facturas / saldo
    if re.search(
        r"(descarg|baj(a|ame|á)|imprim).*(boleta|factura)|(boleta|factura).*(descarg|baj|imprim|pendiente|debo|deber|adeud)",
        text,
    ):
        return "descargar_boletas"

    # Trámites del socio (antes que perfil / reclamo form)
    if not is_admin and re.search(
        r"\b(tr[aá]mite|tr[aá]mites|seguimiento|estado).{0,30}(reclamo|comercio|tr[aá]mite)?"
        r"|\bmis\s+(reclamos|comercios|tr[aá]mites)\b"
        r"|\b(estado|c[oó]mo\s+va|qu[eé]\s+pas[oó]).{0,20}(reclamo|comercio|tr[aá]mite)",
        text,
    ):
        return "mis_tramites"

    # Admin: navegación del panel
    if is_admin:
        if re.search(r"\b(m[eé]tricas?|estad[ií]sticas?|uso del asistente|cu[aá]ntas consultas)\b", text):
            return "admin_metricas"
        if re.search(
            r"\bnovedad(es)?\b|\bnueva novedad\b|(escribir|publicar|cargar).{0,24}(novedad|nota)",
            text,
        ):
            return "admin_novedad"
        if re.search(r"\b(viaje|viajes|turismo).*(admin|cargar|nuevo)|admin.*(viaje|turismo)\b", text):
            return "admin_viajes"
        if re.search(r"\b(gu[ií]a|contacto).*(admin|cargar)|admin.*gu[ií]a\b", text):
            return "admin_guia"
        if re.search(r"\b(reclamo|reclamos)\b", text):
            return "admin_reclamos"
        if re.search(r"\b(panel|administraci[oó]n|dashboard)\b", text):
            return "admin_panel"

    if re.search(r"\b(turismo|viaje|viajes|colectivo|colectivos|[oó]mnibus|grilla|terminal)\b", text):
        return "viajes"
    if re.search(r"\b(merlo\s*tv|stream|streaming|canal|programaci[oó]n|en vivo)\b", text):
        return "streaming"
    if re.search(
        r"\b(reclamo|reclamar|problema t[eé]cnico|falla)\b"
        r"|\b(no (tengo|funciona|anda|hay|me anda|carga)|sin (internet|se[ñn]al|servicio|tono|luz|gas)|se cort[oó]|cortad[oa])\b",
        text,
    ):
        return "reclamo"
    if re.search(r"\b(pagar|pago).*(factura|boleta)|factura.*(pagar|pago)\b", text):
        return "pago"
    if re.search(r"\b(registrar comercio|adherir|alta comercio|cargar comercio|anotar comercio)\b", text):
        return "guia"
    if re.search(r"\b(gu[ií]a telef[oó]nica|gu[ií]a|farmacia|direcci[oó]n)\b", text):
        return "guia"
    if re.search(r"\b(telefon[ií]a|tel[eé]fono fijo)\b", text):
        return "svc_telefonia"
    if re.search(r"\b(precio|precios|cu[aá]nto (sale|cuesta)|planes? de internet|packs?)\b", text) and re.search(
        r"internet|fibra|megas|plan|pack", text
    ):
        return "senalar_packs"
    if re.search(r"d[oó]nde (est[aá]n|queda|se encuentran)|c[oó]mo llego|ubicaci[oó]n|direcci[oó]n de la coop", text):
        return "senalar_ubicacion"
    if re.search(r"\b(internet|megas|fibra|pack)\b", text):
        return "svc_internet"
    if re.search(r"\b(televisi[oó]n|cable)\b", text) and "merlo" not in text:
        return "svc_television"
    if re.search(r"\b(gnc)\b", text):
        return "svc_gnc"
    if re.search(r"\b(gas envasado|garrafa)\b", text):
        return "svc_gas"
    if re.search(r"\b(sepelio|funeral)\b", text):
        return "svc_sepelio"
    if re.search(r"\b(men[uú]|inicio|home|servicios|qu[eé] pod[eé]s|qu[eé] podes)\b", text):
        return "inicio"
    if re.search(r"\b(saldo|deuda|adeudo|deudas)\b", text):
        return "consultar_saldo"
    if re.search(r"\b(factura|facturas|boleta|boletas)\b", text):
        return "listar_facturas"
    if re.search(r"\b(perfil|mis datos|mi plan|cuenta)\b", text):
        return "obtener_perfil"
    if re.search(r"\b(horario|atenci[oó]n)\b", text):
        return "faq_horarios"
    if re.search(r"\b(plan|planes|mb)\b", text):
        return "faq_planes"
    if re.search(r"\b(contacto|whatsapp|email)\b", text):
        return "faq_contacto"
    if re.search(r"\b(pagar|pago)\b", text):
        return "faq_pagos"
    if "nro_socio=" in text or ("password" in text and "socio" in text):
        return "login_credentials"
    return "faq_default"


def _parse_inline_credentials(mensaje: str) -> dict[str, str]:
    args: dict[str, str] = {}
    m_nro = re.search(r"nro_socio\s*[:=]\s*([^\s,;]+)", mensaje, re.I)
    m_pwd = re.search(r"password\s*[:=]\s*([^\s,;]+)", mensaje, re.I)
    if m_nro:
        args["nro_socio"] = m_nro.group(1).strip("\"'")
    if m_pwd:
        args["password"] = m_pwd.group(1).strip("\"'")
    if not args:
        parsed = parse_tool_args(mensaje)
        if "nro_socio" in parsed:
            args["nro_socio"] = str(parsed["nro_socio"])
        if "password" in parsed:
            args["password"] = str(parsed["password"])
    return args


def _args_viajes(mensaje: str) -> dict[str, str]:
    text = mensaje.lower()
    args: dict[str, str] = {}
    if "san luis" in text:
        args["destino"] = "San Luis"
    if "merlo" in text and "desde" in text:
        args["origen"] = "Merlo"
    return args


async def procesar_fallback(
    registry: ToolRegistry,
    mensaje: str,
    token: str | None,
) -> dict[str, Any]:
    rol = rol_from_token(token)
    intencion = clasificar_intencion(mensaje, rol=rol)

    if intencion == "login_credentials":
        return await registry.execute("login_socio", _parse_inline_credentials(mensaje), token=token)

    if intencion == "login":
        return await registry.execute("pedir_credenciales", {}, token=token)

    if intencion == "registro":
        return await registry.execute("pedir_registro", {}, token=token)

    if intencion == "admin_reclamos":
        return await registry.execute(
            "mostrar_admin_seccion", {"seccion": "admin-reclamos"}, token=token
        )

    if intencion == "admin_viajes":
        return await registry.execute(
            "mostrar_admin_seccion", {"seccion": "admin-viajes"}, token=token
        )

    if intencion == "admin_guia":
        return await registry.execute(
            "mostrar_admin_seccion", {"seccion": "admin-guia"}, token=token
        )

    if intencion == "admin_novedad":
        return await registry.execute(
            "mostrar_admin_seccion", {"seccion": "admin-novedad"}, token=token
        )

    if intencion == "admin_metricas":
        return await registry.execute(
            "mostrar_admin_seccion", {"seccion": "admin-metricas"}, token=token
        )

    if intencion == "admin_panel":
        return await registry.execute(
            "mostrar_admin_seccion", {"seccion": "admin-reclamos"}, token=token
        )

    if intencion == "descargar_boletas":
        return await registry.execute("descargar_boletas_pendientes", {}, token=token)

    if intencion == "mis_tramites":
        return await registry.execute("mostrar_mis_tramites", {}, token=token)

    if intencion == "reclamo":
        # el texto dictado/escrito se usa como descripción para prellenar el formulario
        return await registry.execute("pedir_form_reclamo", {"reclamo": mensaje[:500]}, token=token)

    if intencion == "pago":
        return {
            "ok": True,
            "tipo": "texto",
            "vista": "perfil",
            "contenido": "Elegí una factura en Mi perfil y pedime «pagar factura ID» (ej. pagar factura 2).",
        }

    if intencion == "viajes":
        return await registry.execute("mostrar_viajes", _args_viajes(mensaje), token=token)

    if intencion == "guia":
        return await registry.execute("buscar_comercios", {"busqueda": mensaje}, token=token)

    if intencion == "streaming":
        return await registry.execute("mostrar_streaming", {}, token=token)

    if intencion == "inicio":
        return await registry.execute("mostrar_inicio", {}, token=token)

    if intencion.startswith("senalar_"):
        return await registry.execute(
            "senalar_en_pantalla",
            {"objetivo": "packs-internet" if intencion == "senalar_packs" else "ubicacion"},
            token=token,
        )

    if intencion.startswith("svc_"):
        servicio = intencion.removeprefix("svc_")
        return await registry.execute("mostrar_servicio", {"servicio": servicio}, token=token)

    mapping = {
        "consultar_saldo": ("consultar_saldo", {}),
        "listar_facturas": ("listar_facturas", {}),
        "obtener_perfil": ("obtener_perfil", {}),
        "faq_horarios": ("faq_cooperativa", {"tema": "horarios"}),
        "faq_planes": ("faq_cooperativa", {"tema": "planes"}),
        "faq_contacto": ("faq_cooperativa", {"tema": "contacto"}),
        "faq_pagos": ("faq_cooperativa", {"tema": "pagos"}),
        "faq_default": ("faq_cooperativa", {"tema": "default"}),
    }

    name, args = mapping[intencion]
    result = await registry.execute(name, args, token=token)

    if result.get("suggest_form") or result.get("error") == "auth_required":
        form = await registry.execute("pedir_credenciales", {}, token=token)
        form["contenido"] = result.get("message") or "Para continuar necesitás iniciar sesión."
        return form

    return result
