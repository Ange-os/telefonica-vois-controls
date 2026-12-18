from __future__ import annotations

from typing import Any

from app.agente.tools.registry import Tool, ToolRegistry

FAQ: dict[str, str] = {
    "horarios": (
        "Atención al socio: lunes a viernes de 08:00 a 14:30 hs. "
        "Sede: Poeta Agüero 770, Villa de Merlo, San Luis. "
        "Atención al Cliente: 02656 – 478 000 / 476 459. WhatsApp: 2656 442919."
    ),
    "planes": (
        "Internet fibra: Origen hasta 300 MB, Evolución hasta 600 MB (el más elegido) "
        "y Futuro hasta 1000 MB. También ADSL donde no hay fibra. "
        "Consultas: 02656 – 474 007. Para contratar, usá WhatsApp desde el inicio."
    ),
    "contacto": (
        "Cooperativa Telefónica Merlo — Poeta Agüero 770, Villa de Merlo, San Luis. "
        "WhatsApp: 2656 442919 · Atención: 02656 – 478 000 / 476 459. "
        "Instagram @cooptelmerlo · Autogestión: micoopmerlosl.com.ar"
    ),
    "pagos": (
        "Podés consultar saldo y facturas desde este asistente o en la WebApp de autogestión. "
        "También en caja (Cobranzas: 02656 – 472 418 / 472 410) o con débito automático. "
        "El pago online demo usa Mercado Pago desde el perfil."
    ),
    "default": (
        "Soy el asistente de la Cooperativa Telefónica Merlo (fundada en 1969). "
        "Puedo abrir Turismo, Merlo TV, la guía comercial, servicios (internet, telefonía, TV, GNC, gas, sepelio) "
        "o tu cuenta. También respondo horarios, planes y contacto."
    ),
}


async def faq_cooperativa(token: str | None = None, tema: str = "default", **_: Any) -> dict[str, Any]:
    key = (tema or "default").lower().strip()
    if key not in FAQ:
        key = "default"
    return {
        "ok": True,
        "tipo": "texto",
        "vista": "faq",
        "contenido": FAQ[key],
        "datos": {"tema": key},
    }


def register_faq_tools(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="faq_cooperativa",
            description=(
                "Responde preguntas frecuentes de la cooperativa. "
                "Temas: horarios, planes, contacto, pagos, default."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "tema": {
                        "type": "string",
                        "enum": ["horarios", "planes", "contacto", "pagos", "default"],
                        "description": "Tema de la FAQ",
                    }
                },
                "required": ["tema"],
                "additionalProperties": False,
            },
            fn=faq_cooperativa,
            requires_auth=False,
        )
    )
