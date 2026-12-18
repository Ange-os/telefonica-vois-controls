from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from app.agente.tools.registry import Tool, ToolRegistry
from app.services import auth_service
from app.utils.security import decode_token


async def pedir_credenciales(token: str | None = None, **_: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "tipo": "formulario",
        "contenido": "Ingresá tu usuario o número de socio y contraseña para continuar.",
        "formulario": {
            "nombre": "login",
            "campos": [
                {"name": "nro_socio", "label": "Usuario o nro. de socio", "type": "text"},
                {"name": "password", "label": "Contraseña", "type": "password"},
            ],
        },
    }


async def pedir_registro(token: str | None = None, **_: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "tipo": "formulario",
        "contenido": (
            "Si es la primera vez, creá un usuario vinculado al número de cuenta de tu factura. "
            "El DNI debe coincidir con el del titular."
        ),
        "formulario": {
            "nombre": "registro",
            "campos": [
                {"name": "nro_cuenta", "label": "Nro. de cuenta", "type": "text"},
                {"name": "dni_titular", "label": "DNI del titular", "type": "text"},
                {"name": "email", "label": "Correo electrónico", "type": "email"},
                {"name": "username", "label": "Nombre de usuario", "type": "text"},
                {"name": "password", "label": "Contraseña", "type": "password"},
            ],
        },
    }


async def login_socio(
    token: str | None = None,
    nro_socio: str = "",
    username: str = "",
    password: str = "",
    **_: Any,
) -> dict[str, Any]:
    ident = (nro_socio or username or "").strip()
    if not ident or not password:
        return {
            "ok": False,
            "error": "missing_credentials",
            "suggest_form": True,
            "message": "Faltan usuario o contraseña.",
        }
    try:
        result = auth_service.login(ident, password)
    except HTTPException as exc:
        return {"ok": False, "error": exc.detail}
    user = result["user"]
    is_admin = (user.get("rol") or "socio") == "admin"
    vista = "admin" if is_admin else "perfil"
    destino = "el panel de administración" if is_admin else "tu perfil"
    return {
        "ok": True,
        "tipo": "datos",
        "vista": vista,
        "contenido": f"Bienvenido/a {user['nombre']}. Ya estás autenticado/a. Te muestro {destino}.",
        "token": result["access_token"],
        "datos": {"user": user},
    }


async def registrar_usuario(
    token: str | None = None,
    nro_cuenta: str = "",
    dni_titular: str = "",
    email: str = "",
    username: str = "",
    password: str = "",
    recaptcha_ok: bool = False,
    **_: Any,
) -> dict[str, Any]:
    try:
        result = auth_service.register(
            {
                "nro_cuenta": nro_cuenta,
                "dni_titular": dni_titular,
                "email": email,
                "username": username,
                "password": password,
                "recaptcha_ok": recaptcha_ok,
            }
        )
    except HTTPException as exc:
        return {"ok": False, "error": exc.detail}
    user = result["user"]
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "perfil",
        "contenido": (
            f"Listo, {user.get('username')}. Tu usuario quedó vinculado a la cuenta "
            f"{user.get('nro_cuenta')}. Ya podés consultar facturas y trámites."
        ),
        "token": result["access_token"],
        "datos": {"user": user},
    }


def socio_id_from_token(token: str | None) -> int | None:
    if not token:
        return None
    try:
        payload = decode_token(token)
        return int(payload["sub"])
    except (ValueError, KeyError, TypeError):
        return None


def rol_from_token(token: str | None) -> str:
    if not token:
        return "anon"
    try:
        payload = decode_token(token)
        return str(payload.get("rol") or "socio")
    except (ValueError, KeyError, TypeError):
        return "anon"


def is_admin_token(token: str | None) -> bool:
    return rol_from_token(token) == "admin"


def register_auth_tools(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="pedir_credenciales",
            description=(
                "Muestra un formulario de login al socio. Usar cuando el usuario quiere "
                "iniciar sesión o cuando una acción requiere autenticación y no hay token."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=pedir_credenciales,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="login_socio",
            description="Autentica con usuario o número de socio y contraseña. Devuelve JWT si es correcto.",
            parameters={
                "type": "object",
                "properties": {
                    "nro_socio": {"type": "string", "description": "Usuario o número de socio"},
                    "username": {"type": "string", "description": "Nombre de usuario (alternativa)"},
                    "password": {"type": "string", "description": "Contraseña"},
                },
                "required": ["password"],
                "additionalProperties": False,
            },
            fn=login_socio,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="pedir_registro",
            description=(
                "Muestra el formulario para crear un usuario limitado (primera vez). "
                "Usar cuando pide registrarse, crear usuario o es la primera vez que entra."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=pedir_registro,
            requires_auth=False,
        )
    )
    registry.register(
        Tool(
            name="registrar_usuario",
            description=(
                "Crea un usuario rol=user vinculado a un nro. de cuenta de factura. "
                "Valida DNI del titular y recaptcha_ok."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "nro_cuenta": {"type": "string"},
                    "dni_titular": {"type": "string"},
                    "email": {"type": "string"},
                    "username": {"type": "string"},
                    "password": {"type": "string"},
                    "recaptcha_ok": {"type": "boolean"},
                },
                "required": [
                    "nro_cuenta",
                    "dni_titular",
                    "email",
                    "username",
                    "password",
                    "recaptcha_ok",
                ],
                "additionalProperties": False,
            },
            fn=registrar_usuario,
            requires_auth=False,
        )
    )
