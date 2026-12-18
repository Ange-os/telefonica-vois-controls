from typing import Any

from app.database import get_cursor


def list_aprobados(q: str | None = None, rubro: str | None = None) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        sql = "SELECT * FROM comercios WHERE estado = 'aprobado'"
        params: list[Any] = []
        if rubro:
            sql += " AND LOWER(rubro) LIKE %s"
            params.append(f"%{rubro.lower()}%")
        if q:
            sql += " AND (LOWER(nombre) LIKE %s OR LOWER(direccion) LIKE %s OR LOWER(rubro) LIKE %s)"
            like = f"%{q.lower()}%"
            params.extend([like, like, like])
        sql += " ORDER BY nombre ASC"
        cur.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]


def list_pendientes() -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            "SELECT * FROM comercios WHERE estado = 'pendiente' ORDER BY fecha_creacion DESC"
        )
        return [dict(r) for r in cur.fetchall()]


def list_all() -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute("SELECT * FROM comercios ORDER BY fecha_creacion DESC")
        return [dict(r) for r in cur.fetchall()]


def list_by_socio(socio_id: int) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT * FROM comercios
            WHERE socio_id = %s
            ORDER BY fecha_creacion DESC
            """,
            (socio_id,),
        )
        return [dict(r) for r in cur.fetchall()]


def create(data: dict[str, Any]) -> dict[str, Any]:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO comercios (socio_id, nombre, rubro, direccion, telefono, beneficio, estado)
            VALUES (%s, %s, %s, %s, %s, %s, 'pendiente')
            RETURNING *
            """,
            (
                data.get("socio_id"),
                data["nombre"],
                data["rubro"],
                data["direccion"],
                data.get("telefono"),
                data.get("beneficio"),
            ),
        )
        return dict(cur.fetchone())


def set_estado(comercio_id: int, estado: str) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute(
            "UPDATE comercios SET estado = %s WHERE id = %s RETURNING *",
            (estado, comercio_id),
        )
        row = cur.fetchone()
        return dict(row) if row else None
