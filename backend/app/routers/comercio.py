from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.deps import get_current_socio_id
from app.repositories import guia_repo

router = APIRouter(prefix="/comercios", tags=["comercios"])


def _public(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "nombre": row["nombre"],
        "telefono": row.get("telefono"),
        "direccion": row["direccion"],
    }


@router.get("")
def listar(
    q: str | None = Query(default=None),
    rubro: str | None = Query(default=None),
) -> list[dict]:
    del rubro
    return [_public(r) for r in guia_repo.list_activos(q=q)]


@router.post("")
def alta(
    _socio_id: Annotated[int, Depends(get_current_socio_id)],
) -> dict:
    raise HTTPException(
        status_code=status.HTTP_410_GONE,
        detail="La guía comercial fue reemplazada por la Guía Telefónica. Consultá contactos en /guia/contactos.",
    )
