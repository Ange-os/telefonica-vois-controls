from typing import Any

from app.database import get_cursor


def normalize_dni(value: str | None) -> str:
    return "".join(ch for ch in str(value or "") if ch.isdigit())


def get_by_nro(nro_cuenta: str) -> dict[str, Any] | None:
    nro = str(nro_cuenta or "").strip()
    if not nro:
        return None
    with get_cursor() as cur:
        cur.execute("SELECT * FROM cuentas WHERE nro_cuenta = %s", (nro,))
        row = cur.fetchone()
        return dict(row) if row else None
