from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.deps import get_current_socio_id
from app.models.schemas import ReclamoCreate
from app.repositories import reclamo_repo

router = APIRouter(prefix="/reclamos", tags=["reclamos"])


def _enrich(row: dict[str, Any]) -> dict[str, Any]:
    data = dict(row)
    for k in ("latitud", "longitud"):
        if data.get(k) is not None:
            data[k] = float(data[k])
    data["maps_url"] = reclamo_repo.maps_url(row)
    data["whatsapp_url"] = reclamo_repo.whatsapp_url(row)
    if data.get("fecha_creacion"):
        data["fecha_creacion"] = data["fecha_creacion"].isoformat()
    return data


@router.post("")
def crear(
    body: ReclamoCreate,
    socio_id: Annotated[int, Depends(get_current_socio_id)],
) -> dict:
    row = reclamo_repo.create({**body.model_dump(), "socio_id": socio_id})
    enriched = _enrich(row)
    return {
        "ok": True,
        "ticket": enriched["id"],
        "reclamo": enriched,
        "contenido": f"Reclamo #{enriched['id']} registrado. Te vamos a contactar a la brevedad.",
    }
