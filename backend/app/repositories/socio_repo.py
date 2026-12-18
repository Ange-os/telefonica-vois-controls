from datetime import datetime
from typing import Any

from app.database import get_cursor
from app.repositories import cuenta_repo


def get_by_nro_socio(nro_socio: str) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute("SELECT * FROM socios WHERE nro_socio = %s", (nro_socio,))
        row = cur.fetchone()
        return dict(row) if row else None


def get_by_username(username: str) -> dict[str, Any] | None:
    ident = str(username or "").strip()
    if not ident:
        return None
    with get_cursor() as cur:
        cur.execute(
            "SELECT * FROM socios WHERE lower(username) = lower(%s)",
            (ident,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def get_by_email(email: str) -> dict[str, Any] | None:
    ident = str(email or "").strip().lower()
    if not ident:
        return None
    with get_cursor() as cur:
        cur.execute("SELECT * FROM socios WHERE lower(email) = %s", (ident,))
        row = cur.fetchone()
        return dict(row) if row else None


def get_by_login(ident: str) -> dict[str, Any] | None:
    value = str(ident or "").strip()
    if not value:
        return None
    found = get_by_username(value)
    if found:
        return found
    return get_by_nro_socio(value)


def get_by_id(socio_id: int) -> dict[str, Any] | None:
    with get_cursor() as cur:
        cur.execute("SELECT * FROM socios WHERE id = %s", (socio_id,))
        row = cur.fetchone()
        return dict(row) if row else None


def billing_socio_id(socio: dict[str, Any]) -> int:
    """Usuarios limitados ven facturas y saldo de la cuenta (titular)."""
    nro = socio.get("nro_cuenta")
    if nro:
        cuenta = cuenta_repo.get_by_nro(str(nro))
        titular_id = cuenta.get("socio_titular_id") if cuenta else None
        if titular_id:
            return int(titular_id)
    return int(socio["id"])


def create_socio(
    *,
    nro_socio: str,
    nombre: str,
    email: str,
    password_hash: str,
    telefono: str | None,
    plan: str | None,
    username: str | None = None,
    dni: str | None = None,
    nro_cuenta: str | None = None,
    rol: str = "socio",
) -> dict[str, Any]:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO socios (
                nro_socio, nombre, email, password_hash, telefono, plan, saldo,
                username, dni, nro_cuenta, rol
            )
            VALUES (%s, %s, %s, %s, %s, %s, 0, %s, %s, %s, %s)
            RETURNING *
            """,
            (
                nro_socio,
                nombre,
                email,
                password_hash,
                telefono,
                plan,
                username or nro_socio,
                dni,
                nro_cuenta,
                rol,
            ),
        )
        return dict(cur.fetchone())


def update_ultimo_login(socio_id: int) -> None:
    with get_cursor() as cur:
        cur.execute(
            "UPDATE socios SET ultimo_login = %s WHERE id = %s",
            (datetime.utcnow(), socio_id),
        )


def to_public(row: dict[str, Any]) -> dict[str, Any]:
    billing_id = billing_socio_id(row)
    saldo = row["saldo"]
    plan = row.get("plan")
    if billing_id != row["id"]:
        titular = get_by_id(billing_id)
        if titular:
            saldo = titular["saldo"]
            plan = titular.get("plan") or plan
    return {
        "id": row["id"],
        "nro_socio": row["nro_socio"],
        "username": row.get("username") or row["nro_socio"],
        "nombre": row["nombre"],
        "email": row["email"],
        "telefono": row.get("telefono"),
        "plan": plan,
        "saldo": saldo,
        "rol": row.get("rol") or "socio",
        "dni": row.get("dni"),
        "nro_cuenta": row.get("nro_cuenta"),
        "ultimo_login": row.get("ultimo_login"),
    }
