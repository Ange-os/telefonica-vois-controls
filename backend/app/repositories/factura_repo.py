from typing import Any

from app.database import get_cursor


def list_by_socio(socio_id: int) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, periodo, monto, vencimiento, estado
            FROM facturas
            WHERE socio_id = %s
            ORDER BY vencimiento DESC NULLS LAST, id DESC
            """,
            (socio_id,),
        )
        return [dict(r) for r in cur.fetchall()]


def proximos_vencimientos(socio_id: int, limit: int = 5) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, periodo, monto, vencimiento, estado
            FROM facturas
            WHERE socio_id = %s AND estado IN ('pendiente', 'vencida')
            ORDER BY vencimiento ASC NULLS LAST
            LIMIT %s
            """,
            (socio_id, limit),
        )
        return [dict(r) for r in cur.fetchall()]


def get_by_id(factura_id: int, socio_id: int | None = None) -> dict[str, Any] | None:
    with get_cursor() as cur:
        if socio_id is None:
            cur.execute(
                "SELECT id, socio_id, periodo, monto, vencimiento, estado FROM facturas WHERE id = %s",
                (factura_id,),
            )
        else:
            cur.execute(
                """
                SELECT id, socio_id, periodo, monto, vencimiento, estado
                FROM facturas WHERE id = %s AND socio_id = %s
                """,
                (factura_id, socio_id),
            )
        row = cur.fetchone()
        return dict(row) if row else None


def mark_pagada(factura_id: int, socio_id: int) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute(
            """
            UPDATE facturas SET estado = 'pagada'
            WHERE id = %s AND socio_id = %s
            RETURNING id, socio_id, periodo, monto, vencimiento, estado
            """,
            (factura_id, socio_id),
        )
        row = cur.fetchone()
        return dict(row) if row else None
