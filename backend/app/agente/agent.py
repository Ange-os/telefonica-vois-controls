from __future__ import annotations

import json
import logging
import re
from typing import Any

from app.agente.deepseek import DeepSeekClient, message_content
from app.agente.intent_fallback import procesar_fallback
from app.agente.tools.auth_tools import register_auth_tools
from app.agente.tools.extra_tools import register_extra_tools
from app.agente.tools.faq_tools import register_faq_tools
from app.agente.tools.registry import ToolRegistry, parse_tool_args
from app.agente.tools.servicios_tools import register_servicios_tools
from app.agente.tools.user_tools import register_user_tools
from app.repositories import chat_repo, metricas_repo

log = logging.getLogger("agente")

_SENSIBLE = re.compile(r"contrase[ñn]a|password|clave|pin\b", re.I)

SYSTEM_PROMPT = """Sos el asistente virtual de la Cooperativa Telefónica Merlo (lema: Avanzando junto a vos).
Fundada en 1969 · Matrícula INAES N° 6678 · Sede: Poeta Agüero 770, Villa de Merlo, San Luis.
El chat es sticky; el contenido 2/3 cambia según tools.

Datos útiles:
- Horario atención: lun–vie 08:00–14:30 · WA 2656 442919 · Atención 02656-478000
- Internet fibra: Origen 300 / Evolución 600 / Futuro 1000 MB · Tel 02656-474007
- Turismo WA 2665-016854 · Merlo TV 02656-476122 · Instagram @cooptelmerlo

INTENCIONES → TOOL (respetá el rol de sesión):
- login → pedir_credenciales / login_socio
- registrarse / crear usuario / primera vez → pedir_registro / registrar_usuario
- perfil / mis datos → obtener_perfil
- trámites / estado de reclamos del socio → mostrar_mis_tramites (NO obtener_perfil)
- deudas / saldo → consultar_saldo
- facturas (listar) → listar_facturas
- descargar / bajar boleta(s) o facturas que debe → descargar_boletas_pendientes
- pagar factura concreta → ofrecer_pago_factura (factura_id)
- SOCIO + reclamo nuevo / problema técnico → pedir_form_reclamo / crear_reclamo
- ADMIN + reclamos / “hoy hubo reclamos” → mostrar_admin_seccion(seccion=admin-reclamos)
- ADMIN + turismo / viajes → mostrar_admin_seccion(seccion=admin-viajes)
- ADMIN + guía telefónica → mostrar_admin_seccion(seccion=admin-guia)
- ADMIN + métricas / estadísticas / uso del asistente → mostrar_admin_seccion(seccion=admin-metricas)
- ADMIN + escribir/publicar novedad → mostrar_admin_seccion(seccion=admin-novedad)
- buscar guía / guía telefónica → buscar_comercios (o mostrar_guia_comercial)
- turismo/viajes/paquetes → mostrar_viajes
- Merlo TV → mostrar_streaming
- servicios institucionales → mostrar_servicio
- "no tengo internet / se cortó / sin señal en <dirección>" → pedir_form_reclamo pasando reclamo y direccion que dijo (el usuario revisa y envía; nunca crees el reclamo vos)
- planes/precios de internet, dónde están, novedades, quiénes son, mis deudas/trámites → senalar_en_pantalla
- horarios/contacto/planes (solo texto) → faq_cooperativa
- inicio → mostrar_inicio

REGLAS:
1. No inventes datos; usá tools o los datos de este prompt.
2. Respuestas 1–3 frases. Si la tool ya trae resumen de trámites, usá ese contenido (no rearmes el perfil).
3. Contratar internet: WhatsApp desde el index (2656 442919).
4. Pago: botón Mercado Pago demo en el chat; boletas se descargan como archivo con descargar_boletas_pendientes.
5. Si el rol es admin, NO abras el formulario de reclamo de socio: usá mostrar_admin_seccion.
6. “Estado de mis trámites / mis reclamos” → mostrar_mis_tramites.
7. Nunca pidas ni repitas contraseñas. Si el historial previo menciona otro tema, usalo solo para entender referencias (“la otra factura”).
"""


_registry: ToolRegistry | None = None
_client = DeepSeekClient()


def get_registry() -> ToolRegistry:
    global _registry
    if _registry is None:
        reg = ToolRegistry()
        register_auth_tools(reg)
        register_user_tools(reg)
        register_faq_tools(reg)
        register_servicios_tools(reg)
        register_extra_tools(reg)
        _registry = reg
    return _registry


def _empty_response(contenido: str, *, vista: str | None = None) -> dict[str, Any]:
    return {
        "tipo": "texto",
        "contenido": contenido,
        "formulario": None,
        "datos": None,
        "token": None,
        "vista": vista,
        "accion": None,
    }


def tool_result_to_response(result: dict[str, Any], fallback_text: str = "") -> dict[str, Any]:
    if result.get("suggest_form") or result.get("error") == "auth_required":
        return {
            "tipo": "formulario",
            "contenido": result.get("message")
            or result.get("contenido")
            or "Para continuar necesitás iniciar sesión.",
            "formulario": {
                "nombre": result.get("formulario_nombre") or "login",
                "campos": [
                    {"name": "nro_socio", "label": "Usuario o nro. de socio", "type": "text"},
                    {"name": "password", "label": "Contraseña", "type": "password"},
                ],
            },
            "datos": None,
            "token": None,
            "vista": result.get("vista"),
            "accion": None,
        }

    tipo = result.get("tipo") or ("datos" if result.get("datos") else "texto")
    contenido = result.get("contenido") or result.get("message") or fallback_text or "Listo."
    if not result.get("ok", True) and result.get("error"):
        contenido = str(result["error"])
        tipo = "texto"

    return {
        "tipo": tipo if tipo in ("texto", "formulario", "datos", "accion") else "texto",
        "contenido": contenido,
        "formulario": result.get("formulario"),
        "datos": result.get("datos"),
        "token": result.get("token"),
        "vista": result.get("vista"),
        "accion": result.get("accion"),
    }


async def _run_deepseek(
    mensaje: str,
    token: str | None,
    vista_actual: str | None = None,
    canal: str = "texto",
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    from app.agente.tools.auth_tools import rol_from_token, socio_id_from_token

    registry = get_registry()
    rol = rol_from_token(token)
    session_note = f"autenticado (rol={rol})" if token else "no autenticado"
    vista_note = vista_actual or "home"
    context = (
        f"\nEstado de sesión: {session_note}."
        f"\nVista actual en pantalla: {vista_note}."
        "\nSi el usuario continúa el tema de la vista actual, priorizá tools de ese servicio."
        "\nSi rol=admin y pide reclamos/turismo/guía/novedad, usá mostrar_admin_seccion (no el form de socio)."
        "\nSi pide estado de trámites/reclamos del socio, usá mostrar_mis_tramites (no obtener_perfil)."
    )
    if canal == "voz":
        context += (
            "\nEl usuario te habla por voz y tu respuesta se lee en voz alta: contestá en 1 o 2 frases "
            "cortas, sin listas, sin símbolos ni URLs. Nunca pidas contraseñas por voz: si hace falta "
            "iniciar sesión, decile que las escriba en el formulario."
        )
    socio_id = socio_id_from_token(token)
    previo = chat_repo.historial(socio_id) if socio_id else []
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT + context},
        *previo,
        {"role": "user", "content": mensaje},
    ]

    last_tool_payload: dict[str, Any] | None = None

    for _ in range(4):
        choice = await _client.chat(messages, tools=registry.schemas())
        tool_calls = choice.get("tool_calls") or []

        if not tool_calls:
            text = message_content(choice).strip()
            if last_tool_payload:
                resp = tool_result_to_response(last_tool_payload, fallback_text=text)
                # Mantener el resumen de la tool en trámites / descargas / admin
                keep_tool_text = last_tool_payload.get("vista") in ("admin",) or (
                    last_tool_payload.get("datos") or {}
                ).get("section") in (
                    "perfil-tramites",
                    "perfil-deudas",
                    "admin-reclamos",
                    "admin-viajes",
                    "admin-guia",
                    "admin-novedad",
                )
                if (
                    text
                    and last_tool_payload.get("tipo") != "formulario"
                    and not keep_tool_text
                    and last_tool_payload.get("accion", {}).get("tipo") != "descargar_boletas"
                ):
                    resp["contenido"] = text
                return resp
            return _empty_response(text or "¿En qué puedo ayudarte?", vista=vista_actual)

        messages.append(
            {
                "role": "assistant",
                "content": choice.get("content"),
                "tool_calls": tool_calls,
            }
        )

        for call in tool_calls:
            fn = call.get("function") or {}
            name = fn.get("name") or ""
            args = parse_tool_args(fn.get("arguments"))
            result = await registry.execute(name, args, token=token)
            last_tool_payload = result
            if meta is not None:
                meta["tema"] = name
            if result.get("token"):
                token = result["token"]
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.get("id"),
                    "content": json.dumps(result, default=str),
                }
            )

            if result.get("tipo") == "formulario" or result.get("suggest_form"):
                return tool_result_to_response(result)

    if last_tool_payload:
        return tool_result_to_response(last_tool_payload)
    return _empty_response("No pude completar la solicitud. Probá de nuevo.")


async def procesar_mensaje(
    *,
    mensaje: str,
    token: str | None = None,
    vista_actual: str | None = None,
    canal: str = "texto",
    duracion_audio_ms: int = 0,
) -> dict[str, Any]:
    mensaje = (mensaje or "").strip()
    if not mensaje:
        return _empty_response("Escribí un mensaje para comenzar.", vista=vista_actual)

    if mensaje.startswith("__LOGIN__"):
        payload = mensaje.removeprefix("__LOGIN__").strip()
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            data = {}
        result = await get_registry().execute(
            "login_socio",
            {"nro_socio": data.get("nro_socio", ""), "password": data.get("password", "")},
            token=token,
        )
        return tool_result_to_response(result)

    if mensaje.startswith("__REGISTER__"):
        payload = mensaje.removeprefix("__REGISTER__").strip()
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            data = {}
        result = await get_registry().execute("registrar_usuario", data, token=token)
        return tool_result_to_response(result)

    if mensaje.startswith("__RECLAMO__"):
        payload = mensaje.removeprefix("__RECLAMO__").strip()
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            data = {}
        result = await get_registry().execute("crear_reclamo", data, token=token)
        return tool_result_to_response(result)

    if mensaje.startswith("__COMERCIO__"):
        payload = mensaje.removeprefix("__COMERCIO__").strip()
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            data = {}
        result = await get_registry().execute("registrar_comercio", data, token=token)
        return tool_result_to_response(result)

    if mensaje.startswith("__PAGO__"):
        payload = mensaje.removeprefix("__PAGO__").strip()
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            data = {}
        result = await get_registry().execute(
            "ofrecer_pago_factura",
            {"factura_id": data.get("factura_id")},
            token=token,
        )
        return tool_result_to_response(result)

    from app.agente.intent_fallback import clasificar_intencion
    from app.agente.tools.auth_tools import rol_from_token, socio_id_from_token

    canal = "voz" if canal == "voz" else "texto"
    rol = rol_from_token(token)
    meta: dict[str, Any] = {"tema": "general", "origen": "llm"}
    resp: dict[str, Any] | None = None

    if _client.enabled:
        try:
            resp = await _run_deepseek(
                mensaje, token, vista_actual=vista_actual, canal=canal, meta=meta
            )
        except Exception as exc:  # noqa: BLE001
            # Se registra el tipo de error, nunca el mensaje del usuario
            log.warning("DeepSeek falló (%s); uso el clasificador local", type(exc).__name__)

    if resp is None:
        meta["origen"] = "fallback"
        meta["tema"] = clasificar_intencion(mensaje, rol=rol)
        result = await procesar_fallback(get_registry(), mensaje, token)
        resp = tool_result_to_response(result)
    else:
        socio_id = socio_id_from_token(token)
        if socio_id and not _SENSIBLE.search(mensaje) and resp.get("tipo") != "formulario":
            try:
                chat_repo.agregar_turno(socio_id, mensaje, resp.get("contenido") or "")
            except Exception:  # noqa: BLE001
                log.warning("No pude guardar la memoria del chat")

    metricas_repo.registrar(
        canal=canal,
        rol=rol,
        tema=meta["tema"],
        origen=meta["origen"],
        duracion_audio_ms=duracion_audio_ms,
    )
    return resp
