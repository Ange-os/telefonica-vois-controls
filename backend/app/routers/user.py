from typing import Annotated, Any

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse

from app.deps import get_current_socio_id
from app.models.schemas import FacturaOut, SaldoResponse, SocioPublic
from app.repositories import reclamo_repo
from app.services import pago_service, user_service

router = APIRouter(prefix="/user", tags=["user"])


def _fecha(value: Any) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


@router.get("/me", response_model=SocioPublic)
def me(socio_id: Annotated[int, Depends(get_current_socio_id)]) -> dict:
    return user_service.get_me(socio_id)


@router.get("/saldo", response_model=SaldoResponse)
def saldo(socio_id: Annotated[int, Depends(get_current_socio_id)]) -> dict:
    return user_service.get_saldo(socio_id)


@router.get("/facturas", response_model=list[FacturaOut])
def facturas(socio_id: Annotated[int, Depends(get_current_socio_id)]) -> list:
    return user_service.list_facturas(socio_id)


@router.get("/reclamos")
def mis_reclamos(socio_id: Annotated[int, Depends(get_current_socio_id)]) -> list[dict]:
    rows = []
    for row in reclamo_repo.list_by_socio(socio_id):
        data = dict(row)
        data["fecha_creacion"] = _fecha(data.get("fecha_creacion"))
        rows.append(
            {
                "id": data["id"],
                "reclamo": data["reclamo"],
                "direccion": data.get("direccion"),
                "estado": data.get("estado") or "abierto",
                "fecha_creacion": data.get("fecha_creacion"),
            }
        )
    return rows


@router.get("/facturas/{factura_id}/boleta", response_class=HTMLResponse)
def boleta(factura_id: int, socio_id: Annotated[int, Depends(get_current_socio_id)]) -> str:
    return pago_service.boleta_html(socio_id, factura_id)


@router.get("/facturas/{factura_id}/pago")
def pago_link(factura_id: int, socio_id: Annotated[int, Depends(get_current_socio_id)]) -> dict:
    return pago_service.pago_info(socio_id, factura_id)


@router.post("/facturas/{factura_id}/simular-pago")
def simular_pago(factura_id: int, socio_id: Annotated[int, Depends(get_current_socio_id)]) -> dict:
    return pago_service.simular_pago(socio_id, factura_id)
