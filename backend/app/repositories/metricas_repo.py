"""Eventos anónimos del agente: sin texto, sin socio, sin IP."""
from __future__ import annotations

from typing import Any

from app.database import get_cursor


def registrar(*, canal: str, rol: str, tema: str, origen: str, duracion_audio_ms: int = 0) -> None:
    try:
        with get_cursor() as cur:
            cur.execute(
                """
                INSERT INTO agente_eventos (canal, rol, tema, origen, duracion_audio_ms)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (canal[:10], rol[:10], tema[:60], origen[:10], max(0, int(duracion_audio_ms))),
            )
    except Exception:  # noqa: BLE001 - las métricas nunca deben romper el chat
        pass


def segundos_audio_hoy() -> int:
    with get_cursor() as cur:
        cur.execute(
            "SELECT COALESCE(SUM(duracion_audio_ms), 0) AS ms FROM agente_eventos WHERE fecha >= CURRENT_DATE"
        )
        return int(cur.fetchone()["ms"]) // 1000


def resumen(dias: int = 30) -> dict[str, Any]:
    dias = max(1, min(int(dias), 180))
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT COUNT(*) AS total,
                   COUNT(*) FILTER (WHERE canal = 'voz') AS voz,
                   COUNT(*) FILTER (WHERE origen = 'fallback') AS fallback,
                   COALESCE(SUM(duracion_audio_ms), 0) AS ms
            FROM agente_eventos WHERE fecha >= NOW() - make_interval(days => %s)
            """,
            (dias,),
        )
        t = cur.fetchone()
        cur.execute(
            """
            SELECT tema, COUNT(*) AS n FROM agente_eventos
            WHERE fecha >= NOW() - make_interval(days => %s)
            GROUP BY tema ORDER BY n DESC LIMIT 8
            """,
            (dias,),
        )
        temas = [{"tema": r["tema"], "n": r["n"]} for r in cur.fetchall()]
        cur.execute(
            """
            SELECT fecha::date AS dia, COUNT(*) AS n FROM agente_eventos
            WHERE fecha >= NOW() - make_interval(days => %s)
            GROUP BY dia ORDER BY dia
            """,
            (dias,),
        )
        por_dia = [{"dia": r["dia"].isoformat(), "n": r["n"]} for r in cur.fetchall()]
    total = int(t["total"])
    return {
        "dias": dias,
        "total": total,
        "pct_voz": round(100 * t["voz"] / total) if total else 0,
        "pct_fallback": round(100 * t["fallback"] / total) if total else 0,
        "minutos_audio": round(int(t["ms"]) / 60000, 1),
        "temas": temas,
        "por_dia": por_dia,
    }
