from typing import Any

from app.database import get_cursor


def list_activos(q: str | None = None) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        sql = "SELECT id, nombre, telefono, direccion FROM guia_contactos WHERE activo = TRUE"
        params: list[Any] = []
        if q:
            like = f"%{q.lower()}%"
            sql += """
                AND (
                    LOWER(nombre) LIKE %s
                    OR LOWER(COALESCE(telefono, '')) LIKE %s
                    OR LOWER(direccion) LIKE %s
                )
            """
            params.extend([like, like, like])
        sql += " ORDER BY nombre ASC"
        cur.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]


def get_by_id(contacto_id: int) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, nombre, telefono, direccion
            FROM guia_contactos
            WHERE id = %s AND activo = TRUE
            """,
            (contacto_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def list_all() -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            "SELECT id, nombre, telefono, direccion, activo FROM guia_contactos ORDER BY nombre ASC"
        )
        return [dict(r) for r in cur.fetchall()]


def create(*, nombre: str, telefono: str | None, direccion: str) -> dict[str, Any]:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO guia_contactos (nombre, telefono, direccion)
            VALUES (%s, %s, %s)
            RETURNING id, nombre, telefono, direccion, activo
            """,
            (nombre, telefono or "", direccion),
        )
        return dict(cur.fetchone())
