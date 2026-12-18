"""Memoria de conversación de usuarios logueados (ventana deslizante)."""
from __future__ import annotations

from app.config import settings
from app.database import get_cursor

MAX_CHARS = 500


def historial(socio_id: int) -> list[dict[str, str]]:
    """Últimos mensajes recientes, del más viejo al más nuevo."""
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT rol, contenido FROM chat_mensajes
            WHERE socio_id = %s AND fecha > NOW() - make_interval(days => %s)
            ORDER BY id DESC LIMIT %s
            """,
            (socio_id, settings.chat_memoria_dias, settings.chat_memoria_max),
        )
        rows = cur.fetchall()
    return [{"role": r["rol"], "content": r["contenido"]} for r in reversed(rows)]


def agregar_turno(socio_id: int, usuario: str, asistente: str) -> None:
    """Guarda el turno y descarta lo que exceda el límite (sale siempre lo más viejo)."""
    with get_cursor() as cur:
        cur.execute(
            "INSERT INTO chat_mensajes (socio_id, rol, contenido) VALUES (%s, 'user', %s), (%s, 'assistant', %s)",
            (socio_id, usuario[:MAX_CHARS], socio_id, asistente[:MAX_CHARS]),
        )
        cur.execute(
            """
            DELETE FROM chat_mensajes
            WHERE socio_id = %s
              AND id NOT IN (
                SELECT id FROM chat_mensajes WHERE socio_id = %s ORDER BY id DESC LIMIT %s
              )
            """,
            (socio_id, socio_id, settings.chat_memoria_max),
        )


def borrar(socio_id: int) -> None:
    with get_cursor() as cur:
        cur.execute("DELETE FROM chat_mensajes WHERE socio_id = %s", (socio_id,))
