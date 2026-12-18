from fastapi import APIRouter, HTTPException, status

from app.repositories import viaje_repo

router = APIRouter(prefix="/viajes", tags=["viajes"])


@router.get("")
def listar_viajes() -> list[dict]:
    return viaje_repo.list_activos()


@router.get("/{viaje_id}")
def detalle_viaje(viaje_id: int) -> dict:
    row = viaje_repo.get_by_id(viaje_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Viaje no encontrado")
    return row
