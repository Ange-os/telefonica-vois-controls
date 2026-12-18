from typing import Any

from app.database import get_cursor


def _store_imagen(imagen: str | None) -> str:
    img = (imagen or "").strip().replace("\\", "/").split("?")[0]
    if not img:
        return ""
    if img.startswith("/media/novedades/"):
        name = img.split("/")[-1]
        if name and ".." not in name:
            return f"/media/novedades/{name}"
        return ""
    if img.startswith("/assets/novedades/"):
        img = img.replace("/assets/novedades/", "", 1)
    return img.split("/")[-1]


def _public_imagen(imagen: str | None) -> str:
    img = (imagen or "").strip()
    if not img:
        return ""
    if img.startswith("/media/") or img.startswith("/assets/") or img.startswith("http"):
        return img
    return f"/assets/novedades/{img.split('/')[-1]}"


def _row(r: Any) -> dict[str, Any]:
    data = dict(r)
    if data.get("fecha"):
        data["fecha"] = data["fecha"].isoformat()
    if data.get("fecha_creacion"):
        data["fecha_creacion"] = data["fecha_creacion"].isoformat()
    data["imagen"] = _public_imagen(data.get("imagen"))
    return data


def list_activas(limit: int = 20) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, titulo, texto, fecha, imagen
            FROM novedades
            WHERE activo = TRUE
            ORDER BY fecha DESC, id DESC
            LIMIT %s
            """,
            (limit,),
        )
        return [_row(r) for r in cur.fetchall()]


def get_by_id(novedad_id: int) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, titulo, texto, fecha, imagen
            FROM novedades
            WHERE id = %s AND activo = TRUE
            """,
            (novedad_id,),
        )
        row = cur.fetchone()
        return _row(row) if row else None


def create(
    *,
    titulo: str,
    texto: str,
    fecha: str | None = None,
    imagen: str | None = None,
    creado_por: int | None = None,
) -> dict[str, Any]:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO novedades (titulo, texto, fecha, imagen, creado_por)
            VALUES (%s, %s, COALESCE(%s::date, CURRENT_DATE), %s, %s)
            RETURNING id, titulo, texto, fecha, imagen, activo
            """,
            (titulo, texto, fecha, _store_imagen(imagen), creado_por),
        )
        return _row(cur.fetchone())


def update(
    novedad_id: int,
    *,
    titulo: str,
    texto: str,
    fecha: str | None = None,
    imagen: str | None = None,
) -> dict[str, Any] | None:
    img = _store_imagen(imagen)
    with get_cursor() as cur:
        cur.execute(
            """
            UPDATE novedades
            SET titulo = %s,
                texto = %s,
                fecha = COALESCE(%s::date, fecha),
                imagen = %s
            WHERE id = %s AND activo = TRUE
            RETURNING id, titulo, texto, fecha, imagen, activo
            """,
            (titulo, texto, fecha, img, novedad_id),
        )
        row = cur.fetchone()
        return _row(row) if row else None
