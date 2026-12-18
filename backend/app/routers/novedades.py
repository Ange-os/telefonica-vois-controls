from fastapi import APIRouter, HTTPException, status

from app.repositories import novedad_repo

router = APIRouter(prefix="/novedades", tags=["novedades"])


@router.get("")
def listar_novedades(limit: int = 20) -> list[dict]:
    return novedad_repo.list_activas(limit=min(limit, 50))


@router.get("/{novedad_id}")
def obtener_novedad(novedad_id: int) -> dict:
    row = novedad_repo.get_by_id(novedad_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Novedad no encontrada")
    return row
