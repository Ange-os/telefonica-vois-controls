from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.deps import require_admin
from app.media import save_novedad_image
from app.models.schemas import GuiaContactoCreate, NovedadCreate, NovedadUpdate, ViajeCreate
from app.repositories import guia_repo, metricas_repo, novedad_repo, reclamo_repo, viaje_repo

router = APIRouter(prefix="/admin", tags=["admin"])


def _reclamo_out(row: dict[str, Any]) -> dict[str, Any]:
    data = dict(row)
    for k in ("latitud", "longitud"):
        if data.get(k) is not None:
            data[k] = float(data[k])
    data["maps_url"] = reclamo_repo.maps_url(row)
    data["whatsapp_url"] = reclamo_repo.whatsapp_url(row)
    if data.get("fecha_creacion"):
        data["fecha_creacion"] = data["fecha_creacion"].isoformat()
    return data


@router.get("/metricas")
def metricas(_admin: Annotated[dict, Depends(require_admin)], dias: int = 30) -> dict:
    return metricas_repo.resumen(dias)


@router.get("/reclamos")
def listar_reclamos(_admin: Annotated[dict, Depends(require_admin)]) -> list[dict]:
    return [_reclamo_out(r) for r in reclamo_repo.list_all()]


@router.get("/guia/contactos")
def listar_guia_admin(_admin: Annotated[dict, Depends(require_admin)]) -> list[dict]:
    return guia_repo.list_all()


@router.post("/guia/contactos")
def crear_contacto_guia(
    body: GuiaContactoCreate,
    _admin: Annotated[dict, Depends(require_admin)],
) -> dict:
    row = guia_repo.create(nombre=body.nombre, telefono=body.telefono, direccion=body.direccion)
    return {"ok": True, "contacto": row}


@router.get("/viajes")
def listar_viajes_admin(_admin: Annotated[dict, Depends(require_admin)]) -> list[dict]:
    return viaje_repo.list_all_admin()


@router.post("/viajes")
def crear_viaje(
    body: ViajeCreate,
    _admin: Annotated[dict, Depends(require_admin)],
) -> dict:
    row = viaje_repo.create(body.model_dump())
    return {"ok": True, "viaje": row}


@router.get("/novedades")
def listar_novedades(_admin: Annotated[dict, Depends(require_admin)]) -> list[dict]:
    return novedad_repo.list_activas(limit=50)


@router.post("/novedades/imagen")
async def subir_imagen_novedad(
    _admin: Annotated[dict, Depends(require_admin)],
    archivo: UploadFile = File(...),
) -> dict:
    url = await save_novedad_image(archivo)
    return {"ok": True, "url": url, "imagen": url}


@router.post("/novedades")
def crear_novedad(
    body: NovedadCreate,
    admin: Annotated[dict, Depends(require_admin)],
) -> dict:
    row = novedad_repo.create(
        titulo=body.titulo,
        texto=body.texto,
        fecha=body.fecha,
        imagen=body.imagen,
        creado_por=admin["id"],
    )
    return {"ok": True, "novedad": row}


@router.put("/novedades/{novedad_id}")
def actualizar_novedad(
    novedad_id: int,
    body: NovedadUpdate,
    _admin: Annotated[dict, Depends(require_admin)],
) -> dict:
    row = novedad_repo.update(
        novedad_id,
        titulo=body.titulo,
        texto=body.texto,
        fecha=body.fecha,
        imagen=body.imagen,
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Novedad no encontrada")
    return {"ok": True, "novedad": row}
