from fastapi import APIRouter, HTTPException, Query, status

from app.repositories import guia_repo

router = APIRouter(prefix="/guia", tags=["guia"])


@router.get("/contactos")
def listar_contactos(q: str | None = Query(default=None)) -> list[dict]:
    return guia_repo.list_activos(q=q)


@router.get("/contactos/{contacto_id}")
def detalle_contacto(contacto_id: int) -> dict:
    row = guia_repo.get_by_id(contacto_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contacto no encontrado")
    return row
