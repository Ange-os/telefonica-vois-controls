import json
from typing import Any
from urllib.parse import quote

from app.database import get_cursor


def _paths(imagen: str | None) -> str:
    if not imagen:
        return ""
    img = imagen.strip()
    if img.startswith("/assets/turismo/"):
        rel = img.removeprefix("/assets/turismo/").lstrip("/")
        encoded = "/".join(quote(part, safe="") for part in rel.split("/"))
        return f"/assets/turismo/{encoded}"
    if img.startswith("/"):
        return img
    encoded = "/".join(quote(part, safe="") for part in img.lstrip("/").split("/"))
    return f"/assets/turismo/{encoded}"


def _row(r: Any) -> dict[str, Any]:
    data = dict(r)
    incluye = data.get("incluye") or []
    if isinstance(incluye, str):
        incluye = json.loads(incluye)
    imagenes = data.get("imagenes") or []
    if isinstance(imagenes, str):
        imagenes = json.loads(imagenes)
    data["incluye"] = incluye
    data["imagenes"] = [_paths(i) for i in imagenes if i]
    data["imagen_portada"] = _paths(data.get("imagen_portada"))
    return data


def list_activos() -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, slug, titulo, subtitulo, imagen_portada
            FROM viajes
            WHERE activo = TRUE
            ORDER BY orden ASC, id ASC
            """
        )
        rows = []
        for r in cur.fetchall():
            item = dict(r)
            item["imagen_portada"] = _paths(item.get("imagen_portada"))
            rows.append(item)
        return rows


def get_by_id(viaje_id: int) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, slug, titulo, subtitulo, fecha_texto, aereos_texto,
                   incluye, imagen_portada, imagenes
            FROM viajes
            WHERE id = %s AND activo = TRUE
            """,
            (viaje_id,),
        )
        row = cur.fetchone()
        return _row(row) if row else None


def get_by_slug(slug: str) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, slug, titulo, subtitulo, fecha_texto, aereos_texto,
                   incluye, imagen_portada, imagenes
            FROM viajes
            WHERE slug = %s AND activo = TRUE
            """,
            (slug,),
        )
        row = cur.fetchone()
        return _row(row) if row else None


def list_all_admin() -> list[dict[str, Any]]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, slug, titulo, subtitulo, activo, orden
            FROM viajes
            ORDER BY orden ASC, id ASC
            """
        )
        return [dict(r) for r in cur.fetchall()]


def create(data: dict[str, Any]) -> dict[str, Any]:
    incluye = data.get("incluye") or []
    imagenes = data.get("imagenes") or []
    img_portada = data.get("imagen_portada") or ""
    if img_portada.startswith("/assets/turismo/"):
        img_portada = img_portada.replace("/assets/turismo/", "", 1)
    imgs_clean = []
    for i in imagenes:
        s = str(i).strip()
        if s.startswith("/assets/turismo/"):
            s = s.replace("/assets/turismo/", "", 1)
        if s:
            imgs_clean.append(s)
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO viajes (
                slug, titulo, subtitulo, fecha_texto, aereos_texto,
                incluye, imagen_portada, imagenes, orden
            )
            VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s::jsonb, %s)
            RETURNING id, slug, titulo, subtitulo, fecha_texto, aereos_texto,
                      incluye, imagen_portada, imagenes, activo, orden
            """,
            (
                data["slug"],
                data["titulo"],
                data.get("subtitulo") or "",
                data.get("fecha_texto") or "",
                data.get("aereos_texto") or "",
                json.dumps(incluye),
                img_portada,
                json.dumps(imgs_clean),
                data.get("orden") or 0,
            ),
        )
        return _row(cur.fetchone())
