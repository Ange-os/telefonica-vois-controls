from typing import Any

from app.database import get_cursor


def create(data: dict[str, Any]) -> dict[str, Any]:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO reclamos (
                socio_id, nombre, apellido, reclamo, direccion, referencia,
                latitud, longitud, telefono_contacto, estado
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'abierto')
            RETURNING *
            """,
            (
                data.get("socio_id"),
                data["nombre"],
                data["apellido"],
                data["reclamo"],
                data["direccion"],
                data.get("referencia"),
                data.get("latitud"),
                data.get("longitud"),
                data.get("telefono_contacto"),
            ),
        )
        return dict(cur.fetchone())


def list_all(limit: int = 100) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT * FROM reclamos
            ORDER BY fecha_creacion DESC
            LIMIT %s
            """,
            (limit,),
        )
        return [dict(r) for r in cur.fetchall()]


def list_by_socio(socio_id: int, limit: int = 50) -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT * FROM reclamos
            WHERE socio_id = %s
            ORDER BY fecha_creacion DESC
            LIMIT %s
            """,
            (socio_id, limit),
        )
        return [dict(r) for r in cur.fetchall()]


def maps_url(row: dict[str, Any]) -> str | None:
    if row.get("latitud") is not None and row.get("longitud") is not None:
        return f"https://www.google.com/maps?q={row['latitud']},{row['longitud']}"
    if row.get("direccion"):
        from urllib.parse import quote_plus

        return f"https://www.google.com/maps/search/?api=1&query={quote_plus(row['direccion'])}"
    return None


def whatsapp_url(row: dict[str, Any]) -> str | None:
    tel = (row.get("telefono_contacto") or "").replace(" ", "").replace("-", "")
    if not tel:
        return None
    if not tel.startswith("549") and tel.startswith("0"):
        tel = "549" + tel.lstrip("0")
    from urllib.parse import quote

    text = quote(f"Hola, te contactamos por el reclamo #{row['id']}: {row['reclamo'][:80]}")
    return f"https://wa.me/{tel}?text={text}"
