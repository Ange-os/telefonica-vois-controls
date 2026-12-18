from typing import Any

from fastapi import HTTPException, status

from app.repositories import factura_repo, socio_repo


def get_me(socio_id: int) -> dict[str, Any]:
    socio = socio_repo.get_by_id(socio_id)
    if not socio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Socio no encontrado")
    return socio_repo.to_public(socio)


def get_saldo(socio_id: int) -> dict[str, Any]:
    socio = socio_repo.get_by_id(socio_id)
    if not socio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Socio no encontrado")
    public = socio_repo.to_public(socio)
    billing_id = socio_repo.billing_socio_id(socio)
    vencimientos = factura_repo.proximos_vencimientos(billing_id)
    return {
        "saldo": public["saldo"],
        "proximos_vencimientos": [
            {
                "id": v["id"],
                "periodo": v["periodo"],
                "monto": float(v["monto"]),
                "vencimiento": v["vencimiento"].isoformat() if v["vencimiento"] else None,
                "estado": v["estado"],
            }
            for v in vencimientos
        ],
    }


def list_facturas(socio_id: int) -> list[dict[str, Any]]:
    socio = socio_repo.get_by_id(socio_id)
    if not socio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Socio no encontrado")
    billing_id = socio_repo.billing_socio_id(socio)
    rows = factura_repo.list_by_socio(billing_id)
    return [
        {
            "id": r["id"],
            "periodo": r["periodo"],
            "monto": r["monto"],
            "vencimiento": r["vencimiento"],
            "estado": r["estado"],
        }
        for r in rows
    ]
