from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from app.agente.tools.auth_tools import socio_id_from_token
from app.agente.tools.registry import Tool, ToolRegistry
from app.services import user_service


async def obtener_perfil(token: str | None = None, **_: Any) -> dict[str, Any]:
    socio_id = socio_id_from_token(token)
    if socio_id is None:
        return {"ok": False, "error": "auth_required", "suggest_form": True}
    try:
        user = user_service.get_me(socio_id)
    except HTTPException as exc:
        return {"ok": False, "error": exc.detail}
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "perfil",
        "contenido": f"Perfil de {user['nombre']} (socio {user['nro_socio']}).",
        "datos": {"user": user},
    }


async def consultar_saldo(token: str | None = None, **_: Any) -> dict[str, Any]:
    socio_id = socio_id_from_token(token)
    if socio_id is None:
        return {"ok": False, "error": "auth_required", "suggest_form": True}
    try:
        saldo = user_service.get_saldo(socio_id)
    except HTTPException as exc:
        return {"ok": False, "error": exc.detail}
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "perfil",
        "contenido": f"Tu saldo actual es ${float(saldo['saldo']):.2f}.",
        "datos": {"saldo": saldo},
    }


async def listar_facturas(token: str | None = None, **_: Any) -> dict[str, Any]:
    socio_id = socio_id_from_token(token)
    if socio_id is None:
        return {"ok": False, "error": "auth_required", "suggest_form": True}
    try:
        facturas = user_service.list_facturas(socio_id)
    except HTTPException as exc:
        return {"ok": False, "error": exc.detail}
    serializable = [
        {
            **f,
            "monto": float(f["monto"]),
            "vencimiento": f["vencimiento"].isoformat() if f.get("vencimiento") else None,
        }
        for f in facturas
    ]
    return {
        "ok": True,
        "tipo": "datos",
        "vista": "perfil",
        "contenido": f"Tenés {len(serializable)} factura(s) registradas.",
        "datos": {"facturas": serializable, "section": "perfil-deudas", "expand": True},
    }


async def mostrar_mis_tramites(token: str | None = None, **_: Any) -> dict[str, Any]:
    from app.repositories import reclamo_repo

    socio_id = socio_id_from_token(token)
    if socio_id is None:
        return {
            "ok": False,
            "error": "auth_required",
            "suggest_form": True,
            "message": "Para ver tus trámites necesitás iniciar sesión.",
        }

    reclamos = reclamo_repo.list_by_socio(socio_id)

    def _fecha(v: Any) -> str | None:
        if v is None:
            return None
        if hasattr(v, "isoformat"):
            return v.isoformat()
        return str(v)

    reclamos_out = [
        {
            "id": r["id"],
            "reclamo": r.get("reclamo"),
            "estado": r.get("estado") or "abierto",
            "fecha_creacion": _fecha(r.get("fecha_creacion")),
        }
        for r in reclamos
    ]

    abiertos_r = [r for r in reclamos_out if r["estado"] in ("abierto", "en_proceso", "pendiente")]
    cerrados_r = [r for r in reclamos_out if r["estado"] in ("cerrado", "resuelto", "rechazado")]

    if not reclamos_out:
        contenido = "No tenés trámites cargados todavía. Te abro la sección por si querés revisar."
    else:
        partes: list[str] = []
        if abiertos_r:
            partes.append(f"{len(abiertos_r)} reclamo(s) abierto(s)")
        if cerrados_r:
            partes.append(f"{len(cerrados_r)} reclamo(s) cerrado(s)")
        if not partes:
            partes.append(f"{len(reclamos_out)} reclamo(s) registrados")
        contenido = "Resumen de tus trámites: " + "; ".join(partes) + ". Te abro el detalle en pantalla."

    return {
        "ok": True,
        "tipo": "datos",
        "vista": "perfil",
        "contenido": contenido,
        "datos": {
            "section": "perfil-tramites",
            "expand": True,
            "reclamos": reclamos_out,
        },
    }


def register_user_tools(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="obtener_perfil",
            description=(
                "Obtiene los datos del socio autenticado y abre la vista perfil "
                "(nombre, plan, email, saldo). NO usar para trámites/reclamos/comercios del socio."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=obtener_perfil,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="consultar_saldo",
            description=(
                "Consulta saldo y vencimientos del socio autenticado. Abre la vista perfil."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=consultar_saldo,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="listar_facturas",
            description=(
                "Lista facturas del socio autenticado. Abre la vista perfil en la UI."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=listar_facturas,
            requires_auth=True,
        )
    )
    registry.register(
        Tool(
            name="mostrar_mis_tramites",
            description=(
                "Socio: muestra el estado de sus reclamos/trámites, "
                "abre el perfil y despliega la sección Trámites. "
                "Usar para: estado de trámites, mis reclamos, seguimiento."
            ),
            parameters={"type": "object", "properties": {}, "additionalProperties": False},
            fn=mostrar_mis_tramites,
            requires_auth=True,
        )
    )
