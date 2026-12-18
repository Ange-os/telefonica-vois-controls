from __future__ import annotations

from html import escape
from typing import Any
from urllib.parse import quote_plus

from fastapi import HTTPException, status

from app.config import settings
from app.repositories import factura_repo, socio_repo

# Link demo Mercado Pago (no es un checkout real)
MERCADOPAGO_DEMO = "https://www.mercadopago.com.ar/"


def _serialize_factura(f: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": f["id"],
        "periodo": f["periodo"],
        "monto": float(f["monto"]),
        "vencimiento": f["vencimiento"].isoformat() if f.get("vencimiento") else None,
        "estado": f["estado"],
    }


def _billing_context(socio_id: int, factura_id: int) -> tuple[dict[str, Any], dict[str, Any]]:
    socio = socio_repo.get_by_id(socio_id)
    if not socio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Factura no encontrada")
    billing_id = socio_repo.billing_socio_id(socio)
    factura = factura_repo.get_by_id(factura_id, billing_id)
    if not factura:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Factura no encontrada")
    titular = socio_repo.get_by_id(billing_id) or socio
    return titular, factura


def boleta_html(socio_id: int, factura_id: int) -> str:
    titular, factura = _billing_context(socio_id, factura_id)
    nro_cuenta = titular.get("nro_cuenta") or titular.get("nro_socio") or "—"

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <title>Boleta {escape(str(factura.get("periodo") or factura_id))}</title>
  <style>
    body {{ font-family: Georgia, serif; color: #14231f; margin: 40px; }}
    .box {{ border: 2px solid #1a3d34; padding: 24px; max-width: 640px; }}
    h1 {{ margin: 0 0 8px; font-size: 22px; }}
    .muted {{ color: #4a635b; font-size: 14px; }}
    .cuenta {{
      display: inline-block; border: 2px solid #c9a227; padding: 8px 14px;
      margin: 8px 0 4px; font-weight: bold;
    }}
    table {{ width: 100%; margin-top: 20px; border-collapse: collapse; }}
    td {{ padding: 8px 0; border-bottom: 1px solid #ddd; }}
    .total {{ font-size: 20px; font-weight: bold; }}
    @media print {{ body {{ margin: 0; }} }}
  </style>
</head>
<body>
  <div class="box">
    <h1>Cooperativa Telefónica Merlo</h1>
    <p class="muted">Comprobante / boleta demo</p>
    <p class="cuenta">Nro. de cuenta: {escape(str(nro_cuenta))}</p>
    <table>
      <tr><td>Titular</td><td>{escape(titular["nombre"])}</td></tr>
      <tr><td>Período</td><td>{escape(str(factura.get("periodo") or "—"))}</td></tr>
      <tr><td>Vencimiento</td><td>{escape(str(factura.get("vencimiento") or "—"))}</td></tr>
      <tr><td>Estado</td><td>{escape(factura["estado"])}</td></tr>
      <tr><td class="total">Monto</td><td class="total">${float(factura["monto"]):.2f}</td></tr>
    </table>
    <p class="muted">Documento de muestra — no fiscal. Podés guardarlo o imprimirlo desde el navegador.</p>
  </div>
</body>
</html>"""


def pago_info(socio_id: int, factura_id: int) -> dict[str, Any]:
    socio, factura = _billing_context(socio_id, factura_id)
    if factura["estado"] == "pagada":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La factura ya está pagada")

    mp = getattr(settings, "mercadopago_demo_url", None) or MERCADOPAGO_DEMO
    q = quote_plus(f"pago factura {factura['periodo']} socio {socio['nro_socio']}")
    return {
        "factura": _serialize_factura(factura),
        "pago_url": f"{mp}?q={q}",
        "boleta_path": f"/user/facturas/{factura_id}/boleta",
        "contenido": (
            f"Podés pagar la factura {factura['periodo']} (${float(factura['monto']):.2f}) "
            "con el botón de Mercado Pago (demo)."
        ),
    }


def simular_pago(socio_id: int, factura_id: int) -> dict[str, Any]:
    """Marca pagada en demo (opcional, tras volver de MP)."""
    socio = socio_repo.get_by_id(socio_id)
    if not socio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Factura no encontrada")
    billing_id = socio_repo.billing_socio_id(socio)
    updated = factura_repo.mark_pagada(factura_id, billing_id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Factura no encontrada")
    return {"ok": True, "factura": _serialize_factura(updated)}
